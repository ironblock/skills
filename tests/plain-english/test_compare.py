"""Tests for the compare of a rewrite with its source. Run from the root of the repository: uv run --with markdown-it-py python -m unittest discover -s tests/plain-english -p test_compare.py"""
import os
import sys
import unittest

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "plugins", "plain-english", "skills", "plain-english")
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


def rewrite(old, new, fmt="markdown"):
    """Every finding that check.py gives for a rewrite: the rules on the rewrite, and the comparison with its source."""
    o, n = document.parse(old, fmt), document.parse(new, fmt)
    return [(f.level, f.rule, f.text) for f in compare.kept_latin(o, n) + compare.check(o, n)]


# For each row of the Words table in SKILL.md: a source, and a rewrite that makes only the change of that row.
WORDS_TABLE = {
    "an unusual word, an idiom or slang": (
        ("The retry flag is a footgun, and two teams lost data with it last month.",
         "The retry flag is easy to misuse, and two teams lost data with it last month."),
        ("The export job runs long on the first day of each month.",
         "The export job takes more time than planned on the first day of each month."),
        ("If you want the full report of the export failures, say the word.",
         "If you want the full report of the export failures, say so.")),
    "a generic phrasal verb": (
        ("We will look into the timeout. Then we will figure out why the job ends up slow at night.",
         "We will investigate the timeout. Then we will find why the job becomes slow at night."),),
    "a verb used as a noun": (
        ("The ask is a repro of the crash on a clean machine.",
         "The request is a reproduction of the crash on a clean machine."),),
    '"since", "as" or "once" between two clauses': (
        ("The upload stopped since the disk was full.", "The upload stopped because the disk was full."),
        ("The upload stopped, as the disk was full.", "The upload stopped because the disk was full."),
        ("As the export job ran, the disk filled.", "When the export job ran, the disk filled."),
        ("Once the disk is full, the upload stops.", "When the disk is full, the upload stops."),
        ("The export job starts once the upload ends.", "The export job starts after the upload ends.")),
    '"while" for a contrast': (
        ("While the fix is small, it touches three services.", "Although the fix is small, it touches three services."),
        ("The old job used 2 GB of memory, while the new job uses 4 GB.",
         "The old job used 2 GB of memory, although the new job uses 4 GB."),
        # A split at the link word: "although" cannot start the second sentence, so the contrast is "But".
        ("The old job used 2 GB of memory, while the new job uses 4 GB.",
         "The old job used 2 GB of memory. But the new job uses 4 GB.")),
    '"per"': (
        ("The worker has a per-job limit of 5 retries.", "The worker has a limit of 5 retries for each job."),
        ("The cache is cold after a deploy, per the design note.", "The cache is cold after a deploy, as the design note says.")),
    '"e.g.", "i.e.", "etc."': (
        ("Use a queue, e.g. SQS, for the retries.", "Use a queue, for example SQS, for the retries."),
        ("The job reads the hard limit, i.e. the limit in the config file.",
         "The job reads the hard limit, that is, the limit in the config file."),
        ("The job reads the hard limit, i.e. the limit in the config file.",
         "The job reads the hard limit. That is, it reads the limit in the config file."),
        ("Three checks run before the deploy: disk, quota and logs. Fix the disk, the quota, etc. first.",
         "Three checks run before the deploy: disk, quota and logs. Fix the disk, the quota and the logs first.")),
    '"~200ms", "3/4", "EOD tomorrow"': (
        ("The export takes ~200ms for each row.", "The export takes about 200 ms for each row."),
        ("This plan is for 2026. The fix ships 3/4, and the export job fails until then.",
         "This plan is for 2026. The fix ships on 2026-03-04, and the export job fails until then."),
        ("The team works in JST, and its day ends at 17:00. Today is 2026-03-04. The fix ships EOD tomorrow.",
         "The team works in JST, and its day ends at 17:00. Today is 2026-03-04. The fix ships at 17:00 JST on 2026-03-05.")),
    '"isn\'t", "Isn\'t the job running?"': (
        ("The job isn't running, and the queue isn't empty.", "The job is not running, and the queue is not empty."),
        ("Isn't the export job running? The queue is full.", "Is the export job running? The queue is full.")),
    "a semicolon, or an arrow used as a verb": (
        ("The disk is full; the upload stopped at 02:00.", "The disk is full. The upload stopped at 02:00."),
        ("Disk full → upload stops. Move the spool to the data volume before the next nightly run of the export job.",
         "When the disk is full, the upload stops. Move the spool to the data volume before the next nightly run of the export job."),
        # The split that the Sentences section shows: "The disk filled. So the upload stopped."
        ("Disk filled → upload stopped at 02:00 on the export worker.",
         "The disk filled. So the upload stopped at 02:00 on the export worker.")),
}


@unittest.skipUnless(document, "needs markdown-it-py")
class WordsTable(unittest.TestCase):
    def test_each_row_has_a_case(self):
        with open(os.path.join(HERE, "SKILL.md"), encoding="utf-8") as f:
            table = f.read().split("## Words", 1)[1].split("\n## ", 1)[0]
        cells = [line.split("|")[1].strip() for line in table.splitlines()
                 if line.startswith("| ") and not line.startswith("| Instead of")]
        self.assertEqual(len(cells), len(WORDS_TABLE))
        for cell, row in zip(cells, WORDS_TABLE):
            with self.subTest(row=row):
                self.assertTrue(cell.startswith(row), cell)

    def test_the_change_of_each_row_gives_no_finding_of_a_changed_claim(self):
        # The rewrite makes only the change that the row asks for. So no finding may say that a claim changed. A change of
        # "while", "as" or an arrow only gets the hint that says when the change is right.
        for row, cases in WORDS_TABLE.items():
            for old, new in cases:
                with self.subTest(row=row, new=new):
                    self.assertEqual([f for f in rewrite(old, new) if f[1] != "words-table"], [])

    def test_a_change_of_while_as_or_an_arrow_gets_one_hint_that_says_when_it_is_right(self):
        # "while", "as" and an arrow can also stand for a time, and a pattern cannot tell which. So the hint does not ask
        # the writer to undo the change: it names the case where the change is right.
        cases = (("The upload stopped, as the disk was full.", "The upload stopped because the disk was full.",
                  '"as" in the source is "because" in the rewrite. The change is right when "as" gives a reason.'),
                 ("The old job used 2 GB of memory, while the new job uses 4 GB.",
                  "The old job used 2 GB of memory. But the new job uses 4 GB.",
                  '"while" in the source is "but" in the rewrite. The change is right when "while" is a contrast.'),
                 ("The old job used 2 GB of memory, while the new job uses 4 GB.",
                  "The old job used 2 GB of memory. The new job, by contrast, uses 4 GB.",
                  '"while" in the source is "by contrast" in the rewrite.'),
                 ("Disk filled → upload stopped at 02:00 on the export worker.",
                  "The disk filled. So the upload stopped at 02:00 on the export worker.",
                  'An arrow in the source is "so" in the rewrite. The change is right when the arrow stands for a cause.'))
        for old, new, start in cases:
            with self.subTest(new=new):
                got = rewrite(old, new)
                self.assertEqual([f[:2] for f in got], [("check", "words-table")])
                self.assertTrue(got[0][2].startswith(start), got[0][2])

    def test_a_hint_for_each_change_of_while_as_or_an_arrow_in_the_table(self):
        hints = [f for cases in WORDS_TABLE.values() for old, new in cases for f in rewrite(old, new) if f[1] == "words-table"]
        self.assertEqual(len(hints), 5)   # 1 for "as", 3 for "while" and 1 for an arrow


@unittest.skipUnless(document, "needs markdown-it-py")
class RealChanges(unittest.TestCase):
    """A change of a claim still gives its finding, also next to a change that the Words table asks for."""

    def test_a_dropped_condition_hedge_or_negation(self):
        for old, new, rule in (("If the disk is full, the upload stops.", "The disk is full, and the upload stops.", "fewer-conditions"),
                               ("The job retries unless the disk is full.", "The job retries, and the disk is full.", "fewer-conditions"),
                               ("Only the export job fails at night.", "The export job fails at night.", "fewer-hedges"),
                               ("The export job may fail at night.", "The export job fails at night.", "fewer-hedges"),
                               ("The export job does not retry at night.", "The export job retries at night.", "fewer-negations")):
            with self.subTest(old=old):
                self.assertEqual(diff(old, new), [("check", rule)])

    def test_a_new_link_word(self):
        for old, new in (("The disk filled. The upload stopped.", "The disk filled. So the upload stopped."),
                         ("The upload stopped. The disk was full.", "The upload stopped because the disk was full."),
                         ("Write the fixture to the temporary folder of the test, and delete the folder at the end of the run.",
                          "Write the fixture to the temporary folder of the test, so that it does not leak, and delete the folder at the end of the run."),
                         # A semicolon is not a link word: the table asks for two sentences, not for a "so".
                         ("The disk filled; the upload stopped.", "The disk filled. So the upload stopped.")):
            with self.subTest(new=new):
                self.assertEqual(diff(old, new), [("check", "more-link-words")])

    def test_while_for_a_time_that_becomes_although_gets_a_hint(self):
        # "while" for a time that becomes "although" changes the claim. A pattern cannot tell a time from a contrast, so
        # each such change gets the hint, and the hint says to keep "while" for a time.
        for old, new in (("The job fails while the disk fills.", "The job fails, although the disk fills."),
                         ("While the job runs, the disk fills.", "Although the job runs, the disk fills."),
                         ("While the deploy runs, watch the logs.", "The deploy runs, but watch the logs."),
                         ("Run the backup right after the deploy, while the disk is idle.",
                          "Run the backup right after the deploy, although the disk is idle."),
                         ("While the export job is running, the disk fills.", "Although the export job is running, the disk fills.")):
            with self.subTest(old=old):
                self.assertEqual(diff(old, new), [("check", "words-table")])
                self.assertIn('keep "while"', texts(old, new, "words-table")[0])
        # A rewrite that the comparison cannot match to its source still gives the count.
        self.assertEqual(diff("The job failed, while running the export.", "The job failed, although it ran the export."),
                         [("check", "fewer-conditions")])

    def test_as_or_an_arrow_that_becomes_when_does_not_explain_a_new_link_word_in_its_sentence(self):
        # "when" is the change of the table for a time. Then a new "so" or "because" in the same sentence is a new claim.
        for old, new in (("As the job started, the disk filled, and the upload stopped.",
                          "When the job started, the disk filled, so the upload stopped."),
                         ("Disk full → upload stops, and the queue grows.", "When the disk is full, upload stops, so the queue grows."),
                         ("Disk full → upload stops at night on the worker.",
                          "When the disk is full, the upload stops at night on the worker because the worker retries.")):
            with self.subTest(new=new):
                self.assertIn(("check", "more-link-words"), diff(old, new))

    def test_a_link_word_that_is_not_in_the_place_of_as_or_the_arrow_is_new(self):
        # "because" stands for "as", and "so" for an arrow, only with the same word before it and after it.
        for old, new in (("Serve the file as the cached copy for the export, and the job passed.",
                          "Serve the file as the copy for the export, so the job passed."),
                         ("Keep the config as it is, and the job retries.", "Keep the config, because the job retries."),
                         ("As we agreed, the export job fails at night, and the disk fills.",
                          "The export job fails at night, so the disk fills."),
                         ("The proxy treats the header as the required token, and the request passes.",
                          "The proxy treats the header like the required token, so the request passes."),
                         ("We moved the export job from v1 → v2 and it failed at night.",
                          "We moved the export job from v1 to v2, so it failed at night."),
                         ("The order is build → test → deploy, and the team waits.",
                          "The order is build, test, then deploy, so the team waits."),
                         ("The config changed the timeout 10 s → 5 s, and the job failed at 02:00.",
                          "The config changed the timeout from 10 s to 5 s, so the job failed at 02:00.")):
            with self.subTest(new=new):
                self.assertEqual(diff(old, new), [("check", "more-link-words")])

    def test_a_link_word_that_turns_the_cause_around_is_new(self):
        # "as" gives the reason after it, and "so" the result after it. So "so" in the place of "as" turns the cause around.
        for old, new in (("The upload stopped, as the disk was full.", "The upload stopped, so the disk was full."),
                         ("Disk filled → upload stopped at 02:00 on the export worker.",
                          "The disk filled because the upload stopped at 02:00 on the export worker.")):
            with self.subTest(new=new):
                self.assertEqual(diff(old, new), [("check", "more-link-words")])

    def test_a_contrast_that_the_rewrite_drops(self):
        self.assertEqual(diff("The old job used 2 GB of memory, while the new job uses 4 GB.",
                              "The old job used 2 GB of memory. The new job uses 4 GB."), [("check", "fewer-conditions")])

    def test_a_change_of_the_table_in_one_sentence_does_not_hide_a_new_claim_in_another(self):
        cases = (("The upload stopped, as the disk was full. The job failed, and the queue grew.",
                  "The upload stopped. The disk was full. The job failed, so the queue grew.", "more-link-words"),
                 ("Disk full → upload stops. The job failed, and the queue grew.",
                  "The disk is full. The upload stops. The job failed, so the queue grew.", "more-link-words"),
                 ("The old job used 2 GB of memory, while the new job uses 4 GB. The job fails at night.",
                  "The old job used 2 GB of memory. The new job uses 4 GB. Although the job fails at night.", "fewer-conditions"))
        for old, new, rule in cases:
            with self.subTest(new=new):
                self.assertIn(("check", rule), diff(old, new))

    def test_as_or_an_arrow_that_does_not_join_two_clauses_does_not_explain_a_new_link_word(self):
        # The Words table changes "as" between two clauses, and an arrow for a verb. "as a proxy", "as input", "doc-as-code"
        # and an arrow in a name are not between two clauses, so a new "so" next to them is still a new claim.
        for old, new in (("The cache works as a proxy, and the export job failed.", "The cache works like a proxy, so the export job failed."),
                         ("The parser takes the log as input and stops the export by raising an error.",
                          "The parser takes the log as input and stops the export because it raises an error."),
                         ("The doc-as-code rule holds, and the build passed.", "The rule of docs in code holds, so the build passed."),
                         ("The draft→release gap is wide, and the team knows it.",
                          "The gap from draft to release is wide, so the team knows it.")):
            with self.subTest(new=new):
                self.assertEqual(diff(old, new), [("check", "more-link-words")])

    def test_so_that_stands_for_a_clause_or_means_very_is_not_a_link_word(self):
        # "say so", "do so" and "if so" stand for a clause, and "so" before a word such as "important" means "very".
        for old, new in (("If you want the report, say the word.", "If you want the report, say so."),
                         ("The cache is load-bearing for the export.", "The cache is so important for the export."),
                         ("Retry the job. If that works, close the ticket.", "Retry the job. If so, close the ticket."),
                         ("The job uses a lot of memory.", "The job uses so much memory."),
                         ("The tests pass for now, and the job runs.", "The tests pass so far, and the job runs."),
                         ("Check the disk, the quota and the rest.", "Check the disk, the quota and so on."),
                         ("Experts say that the cache is fine.", "So-called experts say that the cache is fine.")):
            with self.subTest(new=new):
                self.assertEqual(diff(old, new), [])

    def test_so_after_a_comma_or_at_the_start_of_a_sentence_is_a_link_word(self):
        # ", so many requests failed" is "so" and then "many requests". "so much" before a clause is a link word too.
        for old, new in (("The cache expired, and many requests went to the database.",
                          "The cache expired, so many requests went to the database."),
                         ("The cache expired, and much of the data was lost.", "The cache expired, so much of the data was lost."),
                         ("The cache expired, and on Monday the upload stopped.", "The cache expired, so on Monday the upload stopped."),
                         ("The cache expired, and far fewer requests fail.", "The cache expired, so far fewer requests fail."),
                         ("The cache expired. Many requests went to the database.",
                          "The cache expired. So many requests went to the database."),
                         ("The queue grew, and the disk filled.", "The queue grew so much the disk filled.")):
            with self.subTest(new=new):
                self.assertEqual(diff(old, new), [("check", "more-link-words")])

    def test_so_before_that_is_still_a_link_word(self):
        # "so slow that it fails" says that the job fails because it is slow.
        for old, new in (("The export job is slow, and it fails at night.", "The export job is so slow that it fails at night."),
                         ("The job retries many times, and the queue fills.", "The job retries so many times that the queue fills.")):
            with self.subTest(new=new):
                self.assertEqual(diff(old, new), [("check", "more-link-words")])


@unittest.skipUnless(document, "needs markdown-it-py")
class Texts(unittest.TestCase):
    def test_each_finding_text_of_the_comparison_passes_the_check(self):
        # A small model copies the style of what it reads, so a finding must not use an arrow for a verb, for example.
        old = ("The job may fail if the disk is full, but only on `/var/spool`. See [the log](https://example.test/log). "
               "It ran 3 times.\n\nThe disk filled. The upload stopped.\n")
        new = "The job fails.\n\nThe disk filled. So the upload stopped, because the queue grew.\n\nSo the team must act.\n"
        texts = [f.text for f in findings(old, new)]
        self.assertGreaterEqual(len(texts), 6)
        # The hints for the changes of the Words table, and a finding with more lines than it names.
        for old, new in (("The upload stopped, as the disk was full.", "The upload stopped because the disk was full."),
                         ("The old job used 2 GB, while the new job uses 4 GB.", "The old job used 2 GB. But the new job uses 4 GB."),
                         ("Disk filled → upload stopped at 02:00.", "The disk filled. So the upload stopped at 02:00."),
                         ("".join(f"Job {n} ran.\n\n" for n in range(9)), "".join(f"So job {n} ran.\n\n" for n in range(9)))):
            texts += [f.text for f in findings(old, new)]
        self.assertEqual(sum("The change is right when" in t for t in texts), 3)
        self.assertTrue(any(t.endswith("other lines.") for t in texts))
        got = rules.check(document.parse("\n\n".join(texts)))
        self.assertEqual([(f.rule, f.text) for f in got if f.level == "fix"], [])


@unittest.skipUnless(document, "needs markdown-it-py")
class Lines(unittest.TestCase):
    """Each finding of the comparison has the line of the rewrite where it applies, when the rewrite has one."""

    def lines(self, old, new):
        return [(f.rule, f.line) for f in findings(old, new)]

    def test_a_new_link_word_has_its_line(self):
        self.assertEqual(self.lines("The disk filled.\n\nThe upload stopped.\n", "The disk filled.\n\nSo the upload stopped.\n"),
                         [("more-link-words", 3)])

    def test_each_new_link_word_has_a_line_and_a_change_of_the_same_kind_has_none(self):
        old = "The disk filled, so the upload stopped.\n\nThe export job retried at night.\n\nThe queue grew.\n"
        new = ("The disk filled. Therefore the upload stopped.\n\nThe export job retried at night because the queue was empty.\n\n"
               "So the queue grew.\n")
        got = [f for f in findings(old, new) if f.rule == "more-link-words"]
        self.assertEqual([f.line for f in got], [3])
        self.assertTrue(got[0].text.endswith("A link word that the source does not have is a new claim. Also at L5."), got[0].text)

    def test_a_lost_word_has_the_line_of_its_claim_in_the_rewrite(self):
        old = "The export job runs each night.\n\nThe export job may fail when the disk is full.\n"
        self.assertEqual(self.lines(old, "The export job runs each night.\n\nThe export job fails when the disk is full.\n"),
                         [("fewer-hedges", 3)])

    def test_a_lost_number_or_code_span_has_the_line_of_its_claim(self):
        old = "The export job ran at 02:00.\n\nIt failed on 3 of 12 nodes in `eu-west-1`.\n"
        new = "The export job ran at 02:00.\n\nIt failed on 3 nodes in the region.\n"
        self.assertEqual(sorted(self.lines(old, new)), [("missing-code", 3), ("missing-number", 3)])

    def test_code_with_no_backticks_has_its_line(self):
        self.assertEqual(self.lines("The job runs.\n\nSet `maxItems` to 5.\n", "The job runs.\n\nSet maxItems to 5.\n"),
                         [("missing-code", 3)])

    def test_code_in_a_block_quote_has_the_line_of_the_quote(self):
        got = self.lines("The log says `ENOSPC: no space left on device` at 02:00.",
                         "At 02:00, the log says:\n\n> `ENOSPC: no space left on device`\n")
        self.assertEqual(got, [("missing-code", 3)])

    def test_a_lost_link_has_the_line_of_its_claim(self):
        old = "The job fails at night.\n\nSee [the runbook](https://example.test/runbook) for the fix.\n"
        new = "The job fails at night.\n\nSee the runbook for the fix.\n"
        self.assertEqual(self.lines(old, new), [("missing-link", 3)])

    def test_a_lost_reference_link_has_the_line_of_its_use_and_not_of_its_definition(self):
        old = ("The job fails at night.\n\nSee [the runbook][rb] for the fix.\n\nThe team waits.\n\n"
               "[rb]: https://example.test/runbook\n")
        new = "The job fails at night.\n\nSee the runbook for the fix.\n\nThe team waits.\n"
        self.assertEqual(self.lines(old, new), [("missing-link", 3)])

    def test_a_second_link_to_the_same_place_that_is_lost_has_its_own_line(self):
        old = "See [the runbook](https://example.test/a) for the fix.\n\nThen read [the steps](https://example.test/a) again.\n"
        new = "See [the runbook](https://example.test/a) for the fix.\n\nThen read the steps again.\n"
        self.assertEqual(self.lines(old, new), [("missing-link", 3)])

    def test_a_hint_for_a_change_of_the_words_table_has_the_line_of_the_new_word(self):
        old = "The job runs each night.\n\nThe old job used 2 GB of memory, while the new job uses 4 GB.\n"
        new = "The job runs each night.\n\nThe old job used 2 GB of memory.\nBut the new job uses 4 GB.\n"
        self.assertEqual(self.lines(old, new), [("words-table", 4)])

    def test_a_finding_names_at_most_five_other_lines(self):
        for n, end in ((9, " Also at L3, L5, L7, L9, L11 and 3 other lines."), (7, " Also at L3, L5, L7, L9, L11 and L13.")):
            got = [f for f in findings("".join(f"Job {k} ran.\n\n" for k in range(n)), "".join(f"So job {k} ran.\n\n" for k in range(n)))
                   if f.rule == "more-link-words"]
            with self.subTest(n=n):
                self.assertEqual(got[0].line, 1)
                self.assertTrue(got[0].text.endswith(end), got[0].text)

    def test_a_claim_that_the_rewrite_drops_has_no_line(self):
        old = "The export job runs each night.\n\nThe import job may fail on Sundays.\n"
        self.assertEqual(self.lines(old, "The export job runs each night.\n"), [("fewer-hedges", 0)])


if __name__ == "__main__":
    unittest.main()
