"""Tests for the slack format. Run from the root of the repository: uv run --with markdown-it-py python -m unittest discover -s tests/plain-english -p test_slack.py"""
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "plugins", "plain-english", "skills", "plain-english")
sys.path.insert(0, HERE)
try:
    from plainlint import compare, document, rules
except ImportError:   # markdown-it-py is not installed
    document = None


def parse(text):
    return document.parse(text, "slack")


def found(text):
    return [(f.rule, f.line) for f in rules.check(parse(text))]


def diff(old, new):
    return [(f.level, f.rule) for f in compare.check(parse(old), parse(new))]


@unittest.skipUnless(document, "needs markdown-it-py")
class CodeBlocks(unittest.TestCase):
    def test_a_code_block_can_open_and_close_on_a_line_of_code(self):
        text = ("The export job failed again at 02:00.\n```ENOSPC: no space left on device\nat /var/spool/export```\n"
                "The disk isn't full; the quota is.\nWe'll restart the job after the resize.\n")
        self.assertEqual(found(text), [("semicolon", 4), ("contraction", 4), ("contraction", 5)])
        self.assertEqual(parse(text).code, ["ENOSPC: no space left on device\nat /var/spool/export"])

    def test_a_code_block_can_open_after_text(self):
        self.assertEqual(found("Here is the error: ```\nERROR; disk full -> retry\n```\nThe disk isn't full; the quota is.\n"),
                         [("semicolon", 4), ("contraction", 4)])
        self.assertEqual(found("• Run this first: ```\nmake migrate; make check\n```\n• The migration isn't safe to run twice.\n"),
                         [("contraction", 4)])

    def test_the_text_on_a_fence_line_is_code(self):
        self.assertIn(("fix", "missing-code"), diff("The worker logs:\n```ERROR disk full on /var/spool\n```\n",
                                                    "The worker logs:\n```ERROR quota exceeded on /data\n```\n"))
        old = "Run this:\n```kubectl get pods -n export\nkubectl logs export-0```\nThe job failed 3 times.\n"
        self.assertEqual(diff(old, old.replace("3 times", "5 times")), [("fix", "missing-number")])

    def test_two_fences_on_one_line_hold_inline_code(self):
        doc = parse("Run ```make check; make test``` now.\nThe job isn't slow.")
        self.assertEqual(doc.code, ["make check; make test"])
        self.assertEqual(found("Run ```make check; make test``` now.\nThe job isn't slow."), [("contraction", 2)])


@unittest.skipUnless(document, "needs markdown-it-py")
class Lines(unittest.TestCase):
    def test_an_indent_is_not_a_code_block(self):
        text = "*Next steps*\n    • Restart the export job; it isn't running.\n    • Check the quota on /var/spool.\n"
        self.assertEqual(found(text), [("semicolon", 2), ("contraction", 2)])
        self.assertEqual(parse(text).code, [])

    def test_an_indented_bullet_is_still_a_list_item(self):
        doc = parse("• The export job failed.\n    ◦ The disk is full.\n        ▪ The quota is low.\n1. Restart the job.\n    • Run the dry run first.")
        self.assertEqual([b.kind for b in doc.blocks], ["item"] * 5)

    def test_a_hash_at_the_start_of_a_line_is_text(self):
        text = ("# of rows that the export wrote last night is 12, and the warehouse expected about 4000 rows "
                "because the upstream table grew after the migration ran.\n")
        self.assertEqual(found(text), [("long-sentence", 1)])
        self.assertTrue(parse(text).blocks[0].text().startswith("# of rows"))
        self.assertEqual(parse("• # of rows is 12.").blocks[0].kind, "item")

    def test_a_label_on_its_own_line_is_a_heading(self):
        for label in ("*Status:*", "*Status*:", ":rotating_light: *Impact*", "🚨 *Impact:*", "*Impact* :warning:"):
            with self.subTest(label=label):
                doc = parse(f"{label}\nThe export job failed at 02:00.\n")
                self.assertEqual([b.kind for b in doc.blocks], ["heading", "paragraph"])
                self.assertEqual([s.words() for _, s in doc.sentences("paragraph", "item")], [6])
        self.assertEqual([b.kind for b in parse("*Status*: open\n*Owner:* <@U024BE7LR>\n").blocks], ["paragraph"] * 2)

    def test_an_emoji_around_a_label_does_not_make_a_new_heading(self):
        body = "\nThe export job failed at 02:00.\n"
        for label in (":rotating_light: *Impact*", "🚨 *Impact:*", "*Impact* :warning:"):
            with self.subTest(label=label):
                self.assertEqual(parse(label + body).blocks[0].text().rstrip(":"), "Impact")
                self.assertEqual(diff("*Impact:*" + body, label + body), [])
                self.assertEqual(diff(label + body, "*Impact:*" + body), [])

    def test_lines_that_start_with_a_pipe_are_lines_of_text(self):
        text = "*Job status*\n| job | state |\n| export | failed; it isn't retried |\n| import | done |\nThe export isn't retried.\n"
        self.assertEqual(found(text), [("semicolon", 3), ("contraction", 3), ("contraction", 5)])
        self.assertTrue(all("\n" not in f.text for f in rules.check(parse(text))))

    def test_a_table_with_a_delimiter_row_is_still_a_table(self):
        doc = parse("| job | state |\n|---|---|\n| export | failed; it isn't retried |\nThe export isn't retried.\n")
        self.assertEqual([(b.kind, b.line) for b in doc.blocks], [("cell", 1)] * 2 + [("cell", 3)] * 2 + [("paragraph", 4)])


@unittest.skipUnless(document, "needs markdown-it-py")
class Marks(unittest.TestCase):
    def test_a_mention_can_start_a_sentence(self):
        text = ("The export to the warehouse finished at 14:02 and the row counts match the source tables. "
                "<@U024BE7LR> please check the finance dashboards before the standup at 15:00 today.\n")
        self.assertEqual(found(text), [])
        self.assertEqual([s.words() for _, s in parse(text).sentences()], [16, 12])

    def test_struck_text_is_not_a_tilde(self):
        self.assertEqual(found("*ETA update*\nThe fix ships in ~3 days~ 5 days, because the review found a second bug.\n"), [])
        self.assertEqual(found("Standup moves from ~Monday~ 10:00 to Tuesday 10:00.\n"), [])
        self.assertEqual(found("The call takes ~200 ms."), [("tilde", 1)])

    def test_the_text_of_a_link_can_be_a_code_span(self):
        old = "The fix is in `retry.py`. See <https://example.test/pull/12|PR 12>.\n"
        new = "The fix is in <https://example.test/blob/retry.py|`retry.py`>. See <https://example.test/pull/12|PR 12>.\n"
        doc = parse(new)
        self.assertEqual(doc.code, ["retry.py"])
        self.assertIn("https://example.test/blob/retry.py", doc.links)
        self.assertEqual([s.words() for _, s in doc.sentences()], [5, 3])
        self.assertEqual(diff(old, new), [])
        self.assertEqual(parse("Run `<https://example.test|y>` as written.").code, ["<https://example.test|y>"])   # a link in code stays code

    def test_an_asterisk_inside_a_word_stays(self):
        self.assertIn("2*1024*1024", parse("Set the buffer to 2*1024*1024 bytes; the old value was too small.\n").blocks[0].text())
        self.assertEqual(parse("The job is *not* done.").blocks[0].text(), "The job is not done.")   # bold still works


@unittest.skipUnless(document, "needs markdown-it-py")
class CommandLine(unittest.TestCase):
    def test_a_finding_after_a_slack_code_block_names_its_line(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "message.txt")
            with open(path, "w", encoding="utf-8") as f:
                f.write("Run this:\n```kubectl get pods -n export\nkubectl logs export-0```\nThe job doesn't retry; it fails.\n")
            r = subprocess.run([sys.executable, os.path.join(HERE, "check.py"), "--format", "slack", path], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertRegex(r.stdout, r"fix +L4 +semicolon")
        self.assertRegex(r.stdout, r"fix +L4 +contraction")


if __name__ == "__main__":
    unittest.main()
