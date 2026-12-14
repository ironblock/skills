"""Tests of the plugin manifests: .claude-plugin/marketplace.json at the root, and the .claude-plugin/plugin.json
of each plugin in plugins/. Each plugin holds its skills in plugins/<plugin>/skills/<skill>/SKILL.md.
Run from the root of the repository: python3 -m unittest discover -s tests/plugin -v"""
import json
import os
import re
import subprocess
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MARKETPLACE = os.path.join(ROOT, ".claude-plugin", "marketplace.json")
SEMVER = re.compile(r"\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?")
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
RESERVED = ("claude-", "anthropic-", "anthropics-", "cc-plugin-")   # plugin names that the validator refuses


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def skill_name(path):
    """The name in the front matter of the SKILL.md at path."""
    front = re.match(r"---\r?\n(.*?)\r?\n---\r?\n", read(path), re.S)
    name = front and re.search(r"^name:[ \t]*([\"']?)([^\s\"']+)\1[ \t]*\r?$", front.group(1), re.M)
    return name.group(2) if name else None


def tracked(pattern):
    """The paths, from the root, of the files that git tracks and that match pattern."""
    listed = subprocess.run(["git", "ls-files", "--", pattern], cwd=ROOT, capture_output=True, text=True, check=True)
    return listed.stdout.split()


class Marketplace(unittest.TestCase):
    def setUp(self):
        self.market = load(MARKETPLACE)
        self.entries = self.market["plugins"]

    def test_has_the_required_fields(self):
        self.assertRegex(self.market["name"], NAME)
        self.assertTrue(self.market["owner"]["name"])
        self.assertTrue(self.entries)

    def test_each_plugin_folder_is_an_entry_of_the_marketplace(self):
        folders = sorted({path.split("/")[1] for path in tracked("plugins/*")})
        sources = sorted(e["source"] for e in self.entries)
        self.assertEqual(sources, [f"./plugins/{d}" for d in folders])

    def test_each_entry_matches_its_plugin_json(self):
        for entry in self.entries:
            with self.subTest(plugin=entry["name"]):
                folder = os.path.join(ROOT, entry["source"])
                manifest = load(os.path.join(folder, ".claude-plugin", "plugin.json"))
                self.assertRegex(entry["name"], NAME)
                self.assertFalse(entry["name"].startswith(RESERVED), "this prefix is reserved for Anthropic")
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
                # claude.ai and Cowork refuse to install a plugin with a bin/ folder at its root
                self.assertFalse(os.path.exists(os.path.join(folder, "bin")))


class Skills(unittest.TestCase):
    def test_each_skill_is_in_the_skills_folder_of_a_plugin(self):
        for path in tracked("*SKILL.md"):
            with self.subTest(skill=path):
                self.assertRegex(path, r"^plugins/[^/]+/skills/[^/]+/SKILL\.md$")

    def test_the_name_of_each_skill_is_the_name_of_its_folder(self):
        for path in tracked("plugins/*/skills/*/SKILL.md"):
            with self.subTest(skill=path):
                self.assertEqual(skill_name(os.path.join(ROOT, path)), path.split("/")[-2])


if __name__ == "__main__":
    unittest.main()
