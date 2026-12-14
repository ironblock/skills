"""Tests for the command line of check.py: how it reads a file, prints, stops early and runs itself under uv.
Run from the root of the repository: uv run --with markdown-it-py python -m unittest discover -s tests/plain-english -p test_cli.py"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "plugins", "plain-english", "skills", "plain-english")
CHECK = os.path.join(HERE, "check.py")
BOM = "\ufeff"   # the byte order mark
try:
    import markdown_it  # noqa: F401
except ImportError:
    markdown_it = None


def bare_env(**extra):
    """The environment for a Python that cannot import markdown-it-py (run with -S: no site-packages)."""
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "VIRTUAL_ENV")}
    return dict(env, **extra)


class Files:
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir)

    def file(self, name, text):
        path = os.path.join(self.dir, name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return path

    def run_check(self, *args, env=None, python=(sys.executable,), check=CHECK):
        return subprocess.run([*python, check, *args], capture_output=True, encoding="utf-8", errors="replace", env=env)

    def broken_check(self):
        """A copy of check.py whose rules fail with an error, as a bug in the code would."""
        shutil.copy(CHECK, self.dir)
        shutil.copytree(os.path.join(HERE, "plainlint"), os.path.join(self.dir, "plainlint"),
                        ignore=shutil.ignore_patterns("__pycache__"))
        with open(os.path.join(self.dir, "plainlint", "rules.py"), "a", encoding="utf-8") as f:
            f.write("\n\ndef check(doc):\n    raise RuntimeError('a bug in a rule')\n")
        return os.path.join(self.dir, "check.py")

    def many_findings(self):
        """A text whose output is larger than a pipe can hold, so the check must wait for its reader."""
        return self.file("many.md", "".join(f"Step {i}: the worker isn't ready; restart it.\n\n" for i in range(3000)))

    def read_one_line(self, cmd, env=None):
        """Run cmd, read one line of its output, then close the pipe, as `| head -1` does."""
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
        first = p.stdout.readline()
        p.stdout.close()
        err = p.stderr.read().decode("utf-8", "replace")
        p.stderr.close()
        return first.decode("utf-8"), p.wait(), err


@unittest.skipUnless(markdown_it, "needs markdown-it-py")
class ByteOrderMark(Files, unittest.TestCase):
    def test_a_file_with_a_byte_order_mark_gives_the_same_findings(self):
        text = "```bash\nmake migrate; ./run.sh -> out.log\n```\n\nThe export job isn't done; retry it after the migration.\n"
        with_bom = json.loads(self.run_check("--json", self.file("bom.md", BOM + text)).stdout)
        without = json.loads(self.run_check("--json", self.file("plain.md", text)).stdout)
        self.assertEqual(with_bom["findings"], without["findings"])
        self.assertEqual([(f["rule"], f["line"]) for f in with_bom["findings"]], [("semicolon", 5), ("contraction", 5)])

    def test_a_byte_order_mark_does_not_hide_a_block_quote_a_code_block_or_a_heading(self):
        cases = [("quote.md", "> The log says it isn't running; retry.\n\nThe job is done.\n", ()),
                 ("fence.slack", "```\nx; y -> z\n```\n\nThe job is done.\n", ("--format", "slack")),
                 ("code.jira", "{code}\nx; y -> z\n{code}\n\nThe job is done.\n", ("--format", "jira")),
                 ("heading.md", "# The export job\n", ())]
        for name, text, flags in cases:
            with self.subTest(name=name):
                r = self.run_check(*flags, "--json", self.file(name, BOM + text))
                self.assertEqual(r.returncode, 0, r.stdout)
                self.assertEqual(json.loads(r.stdout)["sentence_lengths"], [] if name == "heading.md" else [4])

    def test_a_byte_order_mark_in_the_source_of_a_rewrite_is_not_code(self):
        r = self.run_check(self.file("old.md", BOM + "```\nx; y\n```\n\nThe job is done.\n"),
                           self.file("new.md", "```\nx; y\n```\n\nThe job is done.\n"))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("0 to fix, 0 to check", r.stdout)


@unittest.skipUnless(markdown_it, "needs markdown-it-py")
class OutputThatIsNotUtf8(Files, unittest.TestCase):
    def test_a_character_that_the_output_cannot_hold_is_escaped(self):
        arrow = self.file("arrow.md", "Disk full → upload stops.\n")
        semicolon = self.file("semicolon.md", "The export job is late; the disk is full.\n")
        for encoding, path, escaped in (("cp1252", arrow, "\\u2192"), ("latin-1", semicolon, "\\u2026"), ("ascii", semicolon, "\\u2026")):
            with self.subTest(encoding=encoding):
                r = self.run_check(path, env=dict(os.environ, PYTHONIOENCODING=encoding))
                self.assertEqual(r.returncode, 1, r.stderr)
                self.assertIn("1 to fix", r.stdout)
                self.assertIn(escaped, r.stdout)
                self.assertEqual(r.stderr, "")

    def test_a_rewrite_prints_its_findings_in_cp1252(self):
        r = self.run_check(self.file("old.md", "The job may fail.\n"), self.file("new.md", "The job fails.\n"),
                           env=dict(os.environ, PYTHONIOENCODING="cp1252"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("fewer-hedges", r.stdout)

    def test_json_stays_valid_json_in_ascii(self):
        path = self.file("mixed.md", "The naïve job → stops 🔴.\n")
        utf8 = json.loads(self.run_check("--json", path).stdout)
        r = self.run_check("--json", path, env=dict(os.environ, PYTHONIOENCODING="ascii"))
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertTrue(r.stdout.isascii())
        self.assertEqual(json.loads(r.stdout), utf8)


@unittest.skipUnless(markdown_it, "needs markdown-it-py")
class ReaderThatStopsEarly(Files, unittest.TestCase):
    def test_a_closed_pipe_keeps_the_status_and_prints_no_error(self):
        first, status, err = self.read_one_line([sys.executable, CHECK, self.many_findings()])
        self.assertIn("6000 to fix", first)
        self.assertEqual(status, 1)
        self.assertEqual(err, "")

    @unittest.skipUnless(shutil.which("uv"), "needs uv")
    def test_a_closed_pipe_under_the_run_with_uv_keeps_the_status_and_prints_no_error(self):
        first, status, err = self.read_one_line([sys.executable, "-S", CHECK, self.many_findings()], env=bare_env())
        self.assertIn("6000 to fix", first)
        self.assertEqual(status, 1)
        self.assertEqual(err, "")


@unittest.skipUnless(markdown_it, "needs markdown-it-py")
class AnError(Files, unittest.TestCase):
    def test_an_error_gives_status_2(self):
        r = self.run_check(self.file("new.md", "The job is done.\n"), check=self.broken_check())
        self.assertEqual(r.returncode, 2)
        self.assertIn("RuntimeError: a bug in a rule", r.stderr)
        self.assertIn("did not run, because of the error above", r.stderr)
        self.assertEqual(r.stdout, "")

    @unittest.skipUnless(shutil.which("uv"), "needs uv")
    def test_an_error_under_the_run_with_uv_does_not_say_that_the_package_is_missing(self):
        r = self.run_check(self.file("new.md", "The job is done.\n"), check=self.broken_check(),
                           python=(sys.executable, "-S"), env=bare_env())
        self.assertEqual(r.returncode, 2)
        self.assertIn("did not run, because of the error above", r.stderr)
        self.assertNotIn("markdown-it-py", r.stderr)
        self.assertEqual(r.stderr.count("did not run"), 1)


@unittest.skipUnless(markdown_it and shutil.which("uv") and os.path.isdir("/dev/fd"), "needs markdown-it-py, uv and /dev/fd")
class ProcessSubstitution(Files, unittest.TestCase):
    def test_the_run_with_uv_reads_a_path_such_as_dev_fd_63(self):
        """The shell gives such a path for <(...). The run under uv must be able to open it too."""
        read_end, write_end = os.pipe()
        os.write(write_end, b"The job isn't running.\n")
        os.close(write_end)
        try:
            r = subprocess.run([sys.executable, "-S", CHECK, f"/dev/fd/{read_end}"], capture_output=True, text=True,
                               env=bare_env(), pass_fds=(read_end,))
        finally:
            os.close(read_end)
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn(f"/dev/fd/{read_end}: 1 to fix", r.stdout)


if __name__ == "__main__":
    unittest.main()
