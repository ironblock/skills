"""Tests for the compare of a rewrite with its source. Run from the root of the repository: uv run --with markdown-it-py python -m unittest discover -s tests/writing-plain-english -p test_compare.py"""
import os
import sys
import unittest

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "skills", "writing-plain-english")
sys.path.insert(0, HERE)
try:
    from plainlint import compare, document, rules
except ImportError:   # markdown-it-py is not installed
    document = None


def findings(old, new, fmt="markdown"):
    return compare.check(document.parse(old, fmt), document.parse(new, fmt))


def diff(old, new, fmt="markdown"):
    return [(f.level, f.rule) for f in findings(old, new, fmt)]


def texts(old, new, rule, fmt="markdown"):
    return [f.text for f in findings(old, new, fmt) if f.rule == rule]


@unittest.skipUnless(document, "needs markdown-it-py")
class Numbers(unittest.TestCase):
    def test_an_emoji_code_is_not_a_number(self):
        self.assertEqual(diff("The deploy is done :+1:\nThe tests pass :100:\n", "The deploy is done.\nThe tests pass.\n", "slack"), [])
        self.assertEqual(diff("Done :thumbsup::skin-tone-2:", "Done."), [])
        self.assertIn(("fix", "missing-number"), diff("The job ran at 10:30:00.", "The job ran."))   # a time is not an emoji

    def test_a_number_that_the_rewrite_puts_in_backticks_is_not_lost(self):
        for old, new in (("The first error is in /var/log/export/2026-12-01.log on export-worker-3.",
                          "The first error is in `/var/log/export/2026-12-01.log` on `export-worker-3`."),
                         ("The error is in deploy-2.log on node ip-10-0-3-17.",
                          "The error is in `deploy-2.log` on the node `ip-10-0-3-17`."),
                         ("The worker listens on port 8080 and the limit is 500 rows.",
                          "The worker listens on port `8080`, and the limit is `500` rows.")):
            with self.subTest(old=old):
                self.assertEqual(diff(old, new), [])
        self.assertEqual(texts("The limit is 500 rows on port 8080.", "The limit is high on port `8080`.", "missing-number"),
                         ['"500" is in the source and not in the rewrite. Put it back on its claim.'])

    def test_a_leading_zero_does_not_make_a_new_number(self):
        self.assertEqual(diff("The fix ships 3/4, and the export job fails until then.",
                              "The fix ships on 2026-03-04, and the export job fails until then."), [])
        self.assertEqual(diff("The job starts at 9:00.", "The job starts at 09:00."), [])
        self.assertIn(("fix", "missing-number"), diff("The ratio is 1.05.", "The ratio is 1.5."))


@unittest.skipUnless(document, "needs markdown-it-py")
class Code(unittest.TestCase):
    def test_renamed_code_is_not_in_the_rewrite_with_no_backticks(self):
        cases = (("Set `timeout` to 30 seconds.", "Set `read_timeout` to 30 seconds.", "markdown"),
                 ("The loop is in [`retry.py`](https://github.example.test/org/repo/blob/main/retry.py).",
                  "The loop is in [`retries.py`](https://github.example.test/org/repo/blob/main/retry.py).", "markdown"),
                 ("Run {{make check}} after the fix.\n{code:bash}\nkubectl rollout restart deploy/export\n{code}\n",
                  "Run {{make check}} after the fix.\n{code:bash}\nkubectl rollout restart deploy/exporter\n{code}\n", "jira"))
        for old, new, fmt in cases:
            with self.subTest(old=old):
                got = texts(old, new, "missing-code", fmt)
                self.assertEqual(len(got), 1)
                self.assertTrue(got[0].endswith("is in the source and not in the rewrite. Put it back."), got[0])

    def test_code_that_the_rewrite_has_fewer_times_says_how_many(self):
        got = findings("`deploy.log` shows ENOSPC. The first error in `deploy.log` is at 02:00.",
                       "`deploy.log` shows ENOSPC. The first error is at 02:00.")
        self.assertEqual([(f.level, f.rule, f.text) for f in got], [
            ("fix", "missing-code", "`deploy.log` is in backticks 2 times in the source and 1 time in the rewrite. Put it back on its claim.")])
        self.assertIn("also has it with no backticks", texts("Use `x_y` here. Use `x_y` there.", "Use `x_y` here. Use x_y there.", "missing-code")[0])

    def test_code_in_a_block_quote_of_the_rewrite_is_a_hint(self):
        got = findings("The log says `ENOSPC: no space left on device` at 02:00.",
                       "At 02:00, the log says:\n\n> `ENOSPC: no space left on device`\n")
        self.assertEqual([(f.level, f.rule) for f in got], [("check", "missing-code")])
        self.assertIn("text that the check does not read", got[0].text)

    def test_code_that_lost_its_backticks_still_says_so(self):
        self.assertIn("no backticks: add them", texts("Set `maxItems` to 5.", "Set maxItems to 5.", "missing-code")[0])


@unittest.skipUnless(document, "needs markdown-it-py")
class Headings(unittest.TestCase):
    def test_a_heading_is_new_when_its_name_is_only_part_of_a_word_of_the_source(self):
        got = [(f.line, f.text) for f in findings("The export job fails because the disk is full. Move the spool to the data volume.",
                                                  "## Cause\n\nThe export job fails because the disk is full.\n\n## Fix\n\n"
                                                  "Move the spool to the data volume.\n") if f.rule == "new-heading"]
        self.assertEqual([line for line, _ in got], [1, 5])
        self.assertIn(("check", "new-heading"), diff("The job unlinks the lock file and fails.", "## Links\n\nThe job unlinks the lock file and fails."))

    def test_a_heading_that_a_format_changes_is_compared_as_the_check_reads_it(self):
        for old, new in (("*Owner: <@U024BE7LR>*\nThe export job isn't running.\n", "*Owner: <@U024BE7LR>*\nThe export job is not running.\n"),
                         ("*Q&amp;A for the export rollout*\nThe export job is not running yet.\n",) * 2):
            with self.subTest(old=old):
                self.assertEqual(diff(old, new, "slack"), [])


def latin(old, new):
    """The "latin" findings of a rewrite, as check.py joins them: (level, line, text)."""
    doc = document.parse(new)
    got = rules.check(doc) if old is None else compare.kept_latin(document.parse(old), doc)
    return [(f.level, f.line, f.text) for f in got if f.rule == "latin"]


@unittest.skipUnless(document, "needs markdown-it-py")
class Latin(unittest.TestCase):
    def test_etc_that_the_source_has_too_is_a_hint(self):
        got = latin("Check the disk, the quota, etc. before the deploy.", "Check the disk, the quota, etc. first.")
        self.assertEqual(got, [("check", 1, '"etc.": the source has it too. If the source names the other items, write them. '
                                            'If not, keep "etc.", and name it in your reply.')])
        self.assertEqual([lvl for lvl, _, _ in latin("Check the disk etc. first.", "Check the disk etc first.")], ["check"])

    def test_etc_with_no_source_or_not_in_the_source_is_a_fix(self):
        new = "Check the disk, the quota, etc. first."
        for old in (None, "Check the disk and the quota first."):
            with self.subTest(old=old):
                self.assertEqual(latin(old, new), [("fix", 1, '"etc.": write the items by name.')])

    def test_eg_and_ie_stay_a_fix_when_the_source_has_them(self):
        # The fix only changes the words, so the writer does not need anything that the source does not give.
        old = "Use a queue, e.g. SQS. The limit, i.e. the hard limit, is 5."
        self.assertEqual([lvl for lvl, _, _ in latin(old, old)], ["fix", "fix"])

    def test_the_source_gives_the_hint_once_for_each_etc_that_it_has(self):
        got = latin("Check the disk, the quota, etc. first.", "Check the disk, the quota, etc.\n\nThen check the logs, the alerts, etc.")
        self.assertEqual([(lvl, line) for lvl, line, _ in got], [("check", 1), ("fix", 3)])

    def test_two_etc_on_one_line_are_counted_as_two(self):
        # The rules give the same finding twice on the line. The source gives the hint for one of them, and the other stays a fix.
        new = "Check the disk, the quota, etc. first. Then check the logs, the alerts, etc."
        for old, want in (("Check the disk, the quota, etc. first.", [("check", 1), ("fix", 1)]),
                          ("Check the disk etc. first. Then check the logs etc.", [("check", 1)])):
            with self.subTest(old=old):
                self.assertEqual([(lvl, line) for lvl, line, _ in latin(old, new)], want)

    def test_etc_in_code_or_a_quotation_of_the_source_is_not_in_the_source(self):
        new = "Check the disk, the quota, etc. first."
        for old in ("Run `check --disk --quota etc.` first.", 'The ticket says "check the disk, etc." and nothing more.'):
            with self.subTest(old=old):
                self.assertEqual([lvl for lvl, _, _ in latin(old, new)], ["fix"])


@unittest.skipUnless(document, "needs markdown-it-py")
class Excerpts(unittest.TestCase):
    def test_each_finding_shows_its_excerpt_on_one_line(self):
        old = 'The job fails because the disk is full. See <a href="https://example.test/runbook/export\nfails">the runbook</a>.\n'
        new = "**Next\nsteps**\n\nThe job fails.\n\nCause of the\nfailure\n---\n\nThe disk is full.\n"   # a heading on two lines
        got = findings(old, new)
        self.assertEqual(sorted({f.rule for f in got}), ["missing-link", "new-heading"])
        for f in got:
            with self.subTest(rule=f.rule):
                self.assertNotIn("\n", f.text)
        self.assertIn('"Next steps" is not in the source.', [f.text for f in got if f.rule == "new-heading"][0])


@unittest.skipUnless(document, "needs markdown-it-py")
class Counts(unittest.TestCase):
    def test_list_and_table_marks_are_not_words(self):
        self.assertEqual(diff("Check the disk, the quota, the retry limit and the logs.",
                              "Check these things:\n\n- the disk.\n- the quota.\n- the retry limit.\n- the logs.\n"), [])
        self.assertEqual(diff("To list the ids, run `jq '.items[] | .id' runs.json`.",
                              "| Step | Command |\n|---|---|\n| List the ids | `jq '.items[] \\| .id' runs.json` |\n"), [])

    def test_may_the_month_is_not_a_hedge(self):
        self.assertEqual(diff("The job runs until May 5.", "The job runs until 2026-05-05."), [])
        self.assertEqual(diff("The job runs until\nMay.", "The job runs until 2026-05-31."), [])
        for old in ("The job may fail.", "May fail at night.", "The client MAY retry."):
            with self.subTest(old=old):
                self.assertIn(("check", "fewer-hedges"), diff(old, "The job fails."))

    def test_a_not_that_the_check_takes_out_of_a_question_is_not_lost(self):
        # The check tells the writer to write "Is the job running?", so the comparison must not ask for the "not" again.
        old = "Isn't the job running? Can't the worker retry?"
        self.assertEqual(diff(old, "Is the job running? Can the worker retry?"), [])
        self.assertEqual(diff(old, "Is not the job running? Cannot the worker retry?"), [])
        self.assertEqual(diff("The job is running, isn't it?", "Is the job running?"), [])
        # A question that keeps its "not" still counts it.
        for old, new in (("Why isn't the job running?", "Why is the job running?"), ("Can't sign in?", "Can sign in?"),
                         ("The job isn't running.", "The job is running.")):
            with self.subTest(old=old):
                self.assertEqual(diff(old, new), [("check", "fewer-negations")])


if __name__ == "__main__":
    unittest.main()
