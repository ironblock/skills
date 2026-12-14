"""Tests of the plugin manifests: .claude-plugin/marketplace.json at the root, and the .claude-plugin/plugin.json
of each plugin in plugins/. Each plugin holds its skills in plugins/<plugin>/skills/<skill>/SKILL.md.
Run from the root of the repository: python3 -m unittest discover -s tests/plugin -v

Set PLUGIN_BASE_REF to a git ref, such as origin/main, to also check that each plugin whose files changed
since that ref has a new version. With no new version, users who installed the plugin do not get the change."""
import json
import os
import re
import subprocess
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MARKETPLACE = os.path.join(ROOT, ".claude-plugin", "marketplace.json")
PLUGINS = os.path.join(ROOT, "plugins")
SEMVER = re.compile(r"\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?")
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def skill_name(path):
    """The name in the front matter of the SKILL.md at path."""
    front = re.match(r"---\n(.*?)\n---\n", read(path), re.S)
    name = front and re.search(r"^name:\s*(\S+)\s*$", front.group(1), re.M)
    return name.group(1) if name else None


def tracked(pattern):
    """The paths, from the root, of the files that git tracks and that match pattern."""
    listed = subprocess.run(["git", "ls-files", "--", pattern], cwd=ROOT, capture_output=True, text=True, check=True)
    return listed.stdout.split()


def version_at(ref, path):
    """The version in the plugin.json at path in the commit ref, or None if the file is not there."""
    rel = os.path.relpath(path, ROOT)
    shown = subprocess.run(["git", "show", f"{ref}:{rel}"], cwd=ROOT, capture_output=True, text=True)
    return json.loads(shown.stdout).get("version") if shown.returncode == 0 else None


def as_tuple(version):
    return tuple(int(n) for n in version.split("-")[0].split("+")[0].split("."))


class Marketplace(unittest.TestCase):
    def setUp(self):
        self.market = load(MARKETPLACE)
        self.entries = self.market["plugins"]

    def test_has_the_required_fields(self):
        self.assertRegex(self.market["name"], NAME)
        self.assertTrue(self.market["owner"]["name"])
        self.assertTrue(self.entries)

    def test_each_plugin_folder_is_an_entry_of_the_marketplace(self):
        folders = sorted(d for d in os.listdir(PLUGINS) if os.path.isdir(os.path.join(PLUGINS, d)))
        sources = sorted(e["source"] for e in self.entries)
        self.assertEqual(sources, [f"./plugins/{d}" for d in folders])

    def test_each_entry_matches_its_plugin_json(self):
        for entry in self.entries:
            with self.subTest(plugin=entry["name"]):
                folder = os.path.join(ROOT, entry["source"])
                manifest = load(os.path.join(folder, ".claude-plugin", "plugin.json"))
                self.assertRegex(entry["name"], NAME)
                self.assertEqual(os.path.basename(os.path.normpath(folder)), entry["name"])
                self.assertEqual(manifest["name"], entry["name"])
                self.assertEqual(manifest.get("description"), entry.get("description"))
                self.assertNotIn("version", entry, "the version goes only in plugin.json")
                self.assertRegex(manifest["version"], SEMVER)

    def test_each_plugin_has_a_skill_and_the_license(self):
        for entry in self.entries:
            with self.subTest(plugin=entry["name"]):
                folder = os.path.join(ROOT, entry["source"])
                self.assertTrue(tracked(f"plugins/{entry['name']}/skills/*/SKILL.md"))
                self.assertEqual(read(os.path.join(folder, "LICENSE")), read(os.path.join(ROOT, "LICENSE")))


class Skills(unittest.TestCase):
    def test_each_skill_is_in_the_skills_folder_of_a_plugin(self):
        for path in tracked("*SKILL.md"):
            with self.subTest(skill=path):
                self.assertRegex(path, r"^plugins/[^/]+/skills/[^/]+/SKILL\.md$")

    def test_the_name_of_each_skill_is_the_name_of_its_folder(self):
        for path in tracked("plugins/*/skills/*/SKILL.md"):
            with self.subTest(skill=path):
                self.assertEqual(skill_name(os.path.join(ROOT, path)), path.split("/")[-2])


@unittest.skipUnless(os.environ.get("PLUGIN_BASE_REF"), "PLUGIN_BASE_REF is not set")
class VersionChanges(unittest.TestCase):
    def test_a_changed_plugin_has_a_higher_version(self):
        base = os.environ["PLUGIN_BASE_REF"]
        for entry in load(MARKETPLACE)["plugins"]:
            with self.subTest(plugin=entry["name"]):
                folder = os.path.normpath(os.path.join(ROOT, entry["source"]))
                diff = subprocess.run(["git", "diff", "--name-only", f"{base}...HEAD", "--", folder],
                                      cwd=ROOT, capture_output=True, text=True, check=True)
                if not diff.stdout.strip():
                    continue
                path = os.path.join(folder, ".claude-plugin", "plugin.json")
                old, new = version_at(base, path), load(path)["version"]
                if old is not None:
                    self.assertGreater(as_tuple(new), as_tuple(old),
                                       f"{entry['name']} changed since {base}: raise its version in {os.path.relpath(path, ROOT)}")


if __name__ == "__main__":
    unittest.main()
