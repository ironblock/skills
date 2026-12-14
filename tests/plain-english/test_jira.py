"""Tests for the jira format. Run from the root of the repository: uv run --with markdown-it-py python -m unittest discover -s tests/plain-english -p test_jira.py"""
import os
import sys
import unittest

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "plugins", "plain-english", "skills", "plain-english")
sys.path.insert(0, HERE)
try:
    from plainlint import compare, document, rules
except ImportError:   # markdown-it-py is not installed
    document = None


def found(text):
    return [(f.level, f.rule, f.line) for f in rules.check(document.parse(text, "jira"))]


def diff(old, new):
    return [(f.level, f.rule, f.text) for f in compare.check(document.parse(old, "jira"), document.parse(new, "jira"))]


@unittest.skipUnless(document, "needs markdown-it-py")
class CodeBlocks(unittest.TestCase):
    def test_code_in_a_quote_is_not_read_and_the_text_after_the_quote_is(self):
        text = ("h2. Report\n\n{quote}\nThe export stopped. Here is the error:\n{code:java}\n"
                "java.io.IOException: No space left on device; spool=/var/spool\n{code}\n{quote}\n\n"
                "The export job can't write to the spool.\n")
        self.assertEqual(found(text), [("fix", "contraction", 10)])

    def test_an_equal_rewrite_with_code_in_a_quote_has_no_finding(self):
        text = "The log shows:\n{quote}\n{code}\nERROR: disk full; retry later\n{code}\n{quote}\nThe job failed 3 times.\n"
        self.assertEqual(found(text), [])
        self.assertEqual(diff(text, text), [])

    def test_the_text_after_a_quote_is_not_read_as_code(self):
        old = "The log shows:\n{quote}\n{code}\nERROR retry 3 failed\n{code}\n{quote}\nMove the spool.\n"
        new = "The log shows:\n{quote}\n{code}\nERROR retry 5 failed\n{code}\n{quote}\nMove the spool to /data.\n"
        self.assertEqual(diff(old, new), [])

    def test_a_code_block_ends_only_at_its_own_tag_with_no_parameters(self):
        cases = {
            "{code:javascript}\nif (!row.id) {\n  throw {code: 'E_NO_ID', row: row};\n}\nreturn load(row);\n{code}\n"
            "\nThe loader doesn't catch it.\n": 8,
            "{code:python}\nerrors = {code: msg for code, msg in rows}\n{code}\nThe map isn't refreshed.\n": 4,
            '{code:python}\nbody = "{noformat}\\n" + log + "\\n{noformat}"\n{code}\n\nThe bot doesn\'t escape it.\n': 5,
            "{noformat}\nWrap it in {code} and {code:java}; then post it.\n{noformat}\nThe bot isn't done.\n": 4,
        }
        for text, line in cases.items():
            with self.subTest(text=text):
                self.assertEqual(found(text), [("fix", "contraction", line)])

    def test_a_markdown_fence_in_a_code_block_does_not_end_it(self):
        text = "The README says:\n{noformat}\n```bash\nmake check\n```\n{noformat}\n\nThe check doesn't run on Windows.\n"
        self.assertEqual(found(text), [("fix", "contraction", 8)])

    def test_the_text_after_a_closing_tag_is_read(self):
        text = "Run the migration:\n{code:bash}\nmake migrate\n{code} Then the worker isn't blocked; it picks up the next job.\n"
        self.assertEqual(sorted(found(text)), [("fix", "contraction", 4), ("fix", "semicolon", 4)])

    def test_the_text_before_an_opening_tag_is_read_like_a_line(self):
        item = ("# Apply the patch on each worker in the export pool before the nightly window starts at 01:00, "
                "because the scheduler starts new jobs at 02:00, with this command:")
        text = item + " {code:bash}\ngit apply fix-quota.patch\n{code}\n# Restart the worker.\n"
        self.assertEqual(found(text), [("fix", "long-sentence", 1)])
        self.assertEqual(found(text), found(item + "\n# Restart the worker.\n"))

    def test_a_code_macro_on_one_line_keeps_its_code(self):
        old = "The query reads one day:\n{code:sql}SELECT count(*) FROM events WHERE ds = '{{ ds }}'{code}\n"
        new = "The query reads one day:\n{code:sql}\nSELECT count(*) FROM events WHERE ds = '{{ ds }}'\n{code}\n"
        self.assertEqual(diff(old, new), [])
        self.assertEqual(found("Write {code}{quote}a; b{quote}{code} in the ticket.\n"), [])


@unittest.skipUnless(document, "needs markdown-it-py")
class Quotes(unittest.TestCase):
    def test_a_quote_with_text_on_the_line_of_its_tag_is_not_read(self):
        for text in ("h3. What the customer said\n\n{quote}I can't open the report; the page is blank.{quote}\n\n"
                     "The report page loads for other users.\n",
                     "{quote}The export isn't done.\nIt's still at 40 percent.{quote}\nThe export job is slow.\n"):
            with self.subTest(text=text):
                self.assertEqual(found(text), [])

    def test_the_text_around_a_quote_on_one_line_is_read(self):
        self.assertEqual(found("He said {quote}it isn't done{quote} today; we checked.\n"), [("fix", "semicolon", 1)])


@unittest.skipUnless(document, "needs markdown-it-py")
class Macros(unittest.TestCase):
    def test_the_title_of_a_panel_is_a_heading_and_its_tags_are_not_text(self):
        for tag in ("{panel:title=Root cause|borderStyle=dashed}", "{info:title=Root cause}"):
            with self.subTest(tag=tag):
                close = tag[:tag.index(":")] + "}"
                doc = document.parse(f"{tag}\nThe spool disk was full.\n{close}\nThe export job isn't done.\n", "jira")
                self.assertEqual([(b.kind, b.line, b.text()) for b in doc.blocks],
                                 [("heading", 1, "Root cause"), ("paragraph", 2, "The spool disk was full."),
                                  ("paragraph", 4, "The export job isn't done.")])

    def test_a_panel_on_one_line_keeps_only_its_text(self):
        doc = document.parse("{panel}The spool disk was full; the job stopped.{panel}\n", "jira")
        self.assertEqual([b.text() for b in doc.blocks], ["The spool disk was full; the job stopped."])
        self.assertEqual(found("{panel}The spool disk was full; the job stopped.{panel}\n"), [("fix", "semicolon", 1)])

    def test_an_anchor_and_a_color_show_no_text(self):
        doc = document.parse("{anchor:cause}The {color:red}spool disk{color} was full.\n", "jira")
        self.assertEqual(doc.blocks[0].text(), "The spool disk was full.")

    def test_a_tag_in_monospace_is_code(self):
        text = "Use {{ {quote} }} to quote a log; Jira shows the log as written.\nThe export job isn't done.\n"
        self.assertEqual(found(text), [("fix", "semicolon", 1), ("fix", "contraction", 2)])


@unittest.skipUnless(document, "needs markdown-it-py")
class Emoticons(unittest.TestCase):
    def test_an_emoticon_is_an_icon_and_not_an_aside_a_sentence_or_a_semicolon(self):
        cases = {
            "(x) The import job failed (disk full).\n": "asides",
            "(!) The disk is full. The job failed. Retry it. Page the owner.\n": "long-paragraph",
            "The fix shipped ;) and the job ran.\n": "semicolon",
        }
        for text, rule in cases.items():
            with self.subTest(text=text):
                self.assertNotIn(rule, [r for _, r, _ in found(text)])
        doc = document.parse("(/) The export job ran.\n(*) The import job ran.\n", "jira")
        self.assertEqual([b.text() for b in doc.blocks], ["✅ The export job ran.", "⭐ The import job ran."])
        self.assertEqual([s.words() for _, s in doc.sentences()], [4, 4])   # an icon is not a word

    def test_brackets_after_a_word_in_a_link_or_in_code_stay(self):
        doc = document.parse("The function f(x) reads [the log|https://example.test/a/(x)/b]. Run {{a(x) ;)}} now.\n", "jira")
        self.assertEqual(doc.blocks[0].text(), "The function f(x) reads the log. Run `a(x) ;)` now.")
        self.assertEqual(doc.links, ["https://example.test/a/(x)/b"])

    def test_an_emoticon_in_a_link_target_or_a_url_stays_as_written(self):
        old = ("Open [the dashboard|https://example.test/d?flag=(on)] to see the jobs.\n"
               "See also https://example.test/q?mode=(*r) for the queue.\n")
        self.assertEqual(document.parse(old, "jira").links, ["https://example.test/d?flag=(on)", "https://example.test/q?mode=(*r)"])
        new = old.replace("(on)", "(off)").replace("(*r)", "(*g)")    # each pair shows the same icon
        self.assertEqual([r for _, r, _ in diff(old, new)], ["missing-link", "missing-link"])
        self.assertEqual(diff("See [the log|https://example.test/runs/build-(x)] now.\n", "See the log now.\n"),
                         [("fix", "missing-link", "<https://example.test/runs/build-(x)> is in the source and not in the rewrite. Put it back.")])
        doc = document.parse("Open [(x) the failed build|https://example.test/b] now.\n", "jira")
        self.assertEqual(doc.blocks[0].text(), "Open ❌ the failed build now.")   # the text of a link is not its target

    def test_a_question_or_a_warning_after_a_word_ends_a_sentence(self):
        def lengths(text):
            return [s.words() for _, s in document.parse(text, "jira").sentences()]
        text = ("Did the export job finish before the backup started (?) "
                "The import job ran at 02:00 and wrote the log to the spool disk before the retry.\n")
        self.assertEqual(lengths(text), [9, 17])
        self.assertEqual(found(text), [])
        self.assertEqual(lengths("Run {{make}} (?) Then read the log.\n"), [2, 4])   # code is a word
        self.assertEqual(lengths("The disk is full (!) and the job stopped.\n"), [8])
        self.assertEqual(lengths("The job failed. \\\\ (!) Retry the job.\n"), [3, 3])  # after a line break, it is an icon
        doc = document.parse("The job failed (!)[the log|https://example.test/log] has it.\n", "jira")
        self.assertEqual(doc.links, ["https://example.test/log"])   # "(!)[" does not start an image


@unittest.skipUnless(document, "needs markdown-it-py")
class Tables(unittest.TestCase):
    def test_a_pipe_in_a_link_an_image_or_code_does_not_end_a_cell(self):
        cases = {
            "||Job||Runbook||Owner||\n|export|[export runbook|https://wiki.example.com/runbooks/export]|Data team|\n"
            "|backfill|[backfill runbook|https://wiki.example.com/runbooks/backfill]|The owner isn't known yet.|\n": 3,
            "||Panel||Screenshot||Note||\n|Latency|!latency-p99.png|thumbnail!|The p99 latency isn't within the target.|\n": 2,
            "||Check||Command||Result||\n|Row count|{{zcat export.csv.gz|wc -l}}|The count doesn't match.|\n": 2,
        }
        for text, line in cases.items():
            with self.subTest(text=text):
                self.assertEqual(found(text), [("fix", "contraction", line)])

    def test_a_link_in_a_cell_is_a_link(self):
        old = "The data team owns the export job. The runbook is [export runbook|https://wiki.example.com/runbooks/export].\n"
        new = "||Owner||Runbook||\n|Data team|[export runbook|https://wiki.example.com/runbooks/export]|\n"
        self.assertEqual(diff(old, new), [])

    def test_a_cell_past_the_width_of_the_first_row_is_read(self):
        self.assertEqual(found("||A||B||\n|c|d|The cell isn't read.|\n"), [("fix", "contraction", 2)])

    def test_a_row_after_a_code_block_is_a_cell(self):
        long_cell = "The load step reads each compressed file from the spool on the worker disk and writes the rows " \
                    "to the warehouse in batches of 500 rows."
        text = ("||Stage||Note||\n|extract|The extract step reads each partition.|\n{code:bash}\n"
                "airflow tasks run export load\n{code}\n|load|" + long_cell + "|\n")
        self.assertEqual(found(text), [])


@unittest.skipUnless(document, "needs markdown-it-py")
class Lists(unittest.TestCase):
    def test_a_deep_list_item_is_read(self):
        cases = {
            "* The export job failed.\n*** The worker log says the disk isn't mounted.\n* The import job ran.\n": [2],
            "h3. Causes\n\n** The spool can't grow past 50 GB.\n** The quota override is gone.\n": [3],
            "# Stop the scheduler:\n{code:bash}\nsystemctl stop airflow-scheduler\n{code}\n"
            "## The running tasks don't stop; they finish first.\n# Clear the queue.\n": [5, 5],
        }
        for text, lines in cases.items():
            with self.subTest(text=text):
                self.assertEqual([line for _, _, line in found(text)], lines)

    def test_a_list_item_that_starts_with_a_markdown_mark_is_text(self):
        self.assertEqual(found("h3. Alert thresholds\n\n* > 500 ms: the API isn't usable.\n* > 200 ms: open a ticket.\n"),
                         [("fix", "contraction", 3)])


@unittest.skipUnless(document, "needs markdown-it-py")
class Text(unittest.TestCase):
    def test_a_line_that_starts_with_a_markdown_mark_is_text(self):
        text = "h3. Paging rule\n>= 3 failed runs page the engineer; fewer runs don't page anyone.\n"
        self.assertEqual(sorted(found(text)), [("fix", "contraction", 2), ("fix", "semicolon", 2)])
        for line in ("1. The first run is not a list item in Jira.", "+ The plus is text in Jira.", "The first line.\\\\# The second line."):
            with self.subTest(line=line):
                self.assertEqual(document.parse(line, "jira").blocks[-1].kind, "paragraph")

    def test_an_indented_line_is_text(self):
        for indent in ("    ", "\t"):
            text = f"Steps to reproduce:\n{indent}Start the worker.\n{indent}Queue 3 export jobs; the first one can't start.\n"
            with self.subTest(indent=indent):
                self.assertEqual(sorted(found(text)), [("fix", "contraction", 3), ("fix", "semicolon", 3)])

    def test_a_line_break_ends_a_line(self):
        first = "The nightly export job failed at 02:00 because the spool disk on the worker was full again."
        second = "The retry at 02:15 failed for the same reason, and nobody was paged."
        for text in (first + "\\\\" + second, first + " \\\\ " + second, "* " + first + "\\\\" + second):
            with self.subTest(text=text):
                self.assertEqual(found(text), [])
        lengths = [s.words() for _, s in document.parse("The job failed\\\\The retry passed", "jira").sentences()]
        self.assertEqual(lengths, [3, 3])

    def test_subscript_is_not_a_tilde(self):
        self.assertEqual(found("h3. Notes\n\nThe sensor reports CO~2~ in ppm.\n"), [])
        self.assertIn(("fix", "tilde", 1), found("The call takes ~200 ms.\n"))
        self.assertEqual(document.parse("See [the page|http://h/~a~/x].", "jira").links, ["http://h/~a~/x"])


if __name__ == "__main__":
    unittest.main()
