"""Tests for plainlint/document.py: how the check reads a text. Run from the root of the repository: uv run --with markdown-it-py python -m unittest discover -s tests/plain-english -p test_document.py"""
import os
import sys
import unittest

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "plugins", "plain-english", "skills", "plain-english")
sys.path.insert(0, HERE)
try:
    from plainlint import compare, document, rules
except ImportError:   # markdown-it-py is not installed
    document = None


def found(text, fmt="markdown"):
    return [(f.level, f.rule) for f in rules.check(document.parse(text, fmt))]


def found_lines(text, fmt="markdown"):
    return [(f.rule, f.line) for f in rules.check(document.parse(text, fmt))]


def diff(old, new, fmt="markdown"):
    return [(f.level, f.rule) for f in compare.check(document.parse(old, fmt), document.parse(new, fmt))]


def lengths(text, fmt="markdown"):
    """The word count of each sentence of the paragraphs and list items."""
    return [s.words() for _, s in document.parse(text, fmt).sentences("paragraph", "item")]


LONG = "The scheduler then held each new job in the queue until the on-call engineer cleared the spool by hand."   # 19 words


@unittest.skipUnless(document, "needs markdown-it-py")
class Sentences(unittest.TestCase):
    def test_an_emoji_between_two_sentences_does_not_join_them(self):
        first = "The deploy to prod finished at 14:02 and all of the checks passed on the first try."
        for mark, fmt in ((":white_check_mark:", "slack"), ("\u2705", "slack"), ("\u26a0\ufe0f", "markdown")):
            with self.subTest(mark=mark):
                self.assertEqual(len(lengths(f"{first} {mark} {LONG}", fmt)), 2)

    def test_a_sentence_can_start_with_a_mark_a_name_or_a_number(self):
        for start in ("#4512 tracks", "@dana owns", "$5 per TB is", "macOS builds", "iOS builds", "\u00c9milie owns",
                      "-1 means", "'auto' picks"):
            with self.subTest(start=start):
                self.assertEqual(lengths(f"The release is blocked. {start} the fix."), [4, len(start.split()) + 2])

    def test_a_url_does_not_take_the_full_stop_or_the_comma_after_it(self):
        rest = "The export job stopped at 02:14 when the spool volume was full and the scheduler held each new job."
        self.assertEqual(len(lengths(f"The failed run is at https://ci.example.com/runs/4821. {rest}")), 2)
        self.assertEqual(len(lengths(f"The failed run is at <https://ci.example.com/runs/4821>. {rest}")), 2)
        self.assertIn(("check", "pronoun-start"), found("The dashboard is at https://grafana.example.com/d/export. It has one panel."))
        self.assertIn(("fix", "long-paragraph"), found("- Logs: https://ci.example.com/runs/4821. Restart the job. Check the disk. "
                                                        "Clear the spool. Run the export again.\n"))
        self.assertIn(("check", "ing-clause"), found("The deploy changed the key at https://config.example.com/keys/export, "
                                                      "making the cache stale."))

    def test_a_footnote_mark_after_a_full_stop_ends_the_sentence(self):
        text = f"The export job stopped at 02:14 because the spool volume was full.[^1] {LONG}"
        self.assertEqual(lengths(text), [12, 19])

    def test_a_full_stop_inside_a_closing_quotation_mark_ends_the_sentence(self):
        inside = 'The worker log ends with the line "Disk quota exceeded for /var/spool." This is the same error as last week.'
        outside = inside.replace('." This', '". This')
        self.assertEqual(lengths(inside), lengths(outside))
        self.assertEqual(found(inside), [("check", "pronoun-start")])
        self.assertEqual(len(lengths('"Same for the retry path." becomes "The fault." The text is plain.')), 2)

    def test_no_and_dotted_abbreviations(self):
        cases = {
            "Does the job retry after a full disk? No. The scheduler drops the job.": [8, 1, 5],
            "The outage hit the U.S. East region and two zones in Europe.": [12],
            "The backup job runs at 2 a.m. UTC on each weekday.": [11],
            "The vendor contract ends on Dec. 15 at 17:00 UTC.": [10],
            "The loader drops CSV, JSON, Parquet, etc. The next stage reads only Avro.": [7, 6],
            "Some stores are slow. E.g. Postgres takes 3 s to answer.": [4, 7],
            "The form is No. 5 of the set.": [8],
            "Use a managed queue, e.g. SQS, for the retries.": [9],
        }
        for text, want in cases.items():
            with self.subTest(text=text):
                self.assertEqual(lengths(text), want)

    def test_a_marker_after_a_long_sentence_does_not_end_a_sentence(self):
        text = "The export job on the main worker stopped at night and the engineer cleared the spool. B. The worker restarts."
        self.assertEqual(lengths(text), [16, 4])

    def test_a_long_paragraph_of_abbreviations_is_quick(self):
        import time
        text = " ".join(f"Team{i} vs. Team{i + 1}" for i in range(2700)) + " end.\n"   # 8,100 words, and one sentence
        start = time.perf_counter()
        self.assertEqual(len(lengths(text)), 1)
        self.assertLess(time.perf_counter() - start, 2)   # with a search of the whole sentence at each full stop, 4 s

    def test_a_unicode_ellipsis_ends_a_sentence_as_three_dots_do(self):
        text = "The export job waits for the lock on the orders table for ten minutes\u2026 Then the scheduler kills the job."
        self.assertEqual(lengths(text), lengths(text.replace("\u2026", "...")))
        self.assertEqual(len(lengths(text)), 2)

    def test_an_inline_br_is_a_space_between_two_sentences(self):
        self.assertEqual(lengths(f"The export job stopped at 02:14 because the spool volume was full.<br>{LONG}"), [12, 19])


@unittest.skipUnless(document, "needs markdown-it-py")
class WordCount(unittest.TestCase):
    def test_a_bracket_aside_that_wraps_over_a_line_is_one_word(self):
        one_line = "The export failed on the host (the spool volume filled after the migration added three tables) and stopped."
        self.assertEqual(lengths(one_line.replace("after the ", "after the\n")), lengths(one_line))

    def test_an_em_dash_with_no_spaces_is_between_two_words(self):
        spaced = "The nightly export failed \u2014 the spool disk was full \u2014 and the retry did not run."
        self.assertEqual(lengths(spaced.replace(" \u2014 ", "\u2014")), lengths(spaced))

    def test_a_task_box_is_not_a_word(self):
        item = ("The export job retries after a full disk and holds each new job in the queue until the spool has room "
                "for the dump file.")   # 25 words, the most that a sentence can have
        self.assertEqual(lengths(f"- [ ] {item}\n- [x] {item}\n- [X] {item}\n- {item}\n"), [25, 25, 25, 25])
        self.assertEqual(found(f"- [x] {item}\n"), [])


@unittest.skipUnless(document, "needs markdown-it-py")
class TextThatStaysAsWritten(unittest.TestCase):
    def test_a_quotation_that_wraps_over_a_line_is_not_read(self):
        for text in ('The customer wrote "the export isn\'t running and the dashboard\nwon\'t load" in the ticket.',
                     'The log shows the message "export worker can\'t\nreach the spool; retrying" and then the job stops.'):
            with self.subTest(text=text):
                self.assertEqual(found(text), [])

    def test_a_quotation_that_holds_code_shows_the_code(self):
        f = rules.check(document.parse('The worker log says "cannot open `/var/spool/export`"; the job then stops.'))[0]
        self.assertIn('"cannot open `/var/spool/export`"', f.text)
        old = 'The worker log says "cannot open `/var/spool/export`" after each run.'
        new = 'The `export` worker fails after each run. Its log says "cannot open `/var/spool/export`" each time.'
        self.assertNotIn(("fix", "missing-number"), diff(old, new))

    def test_html_code_is_not_read(self):
        self.assertEqual(found("Set <code>EXPORT_MODE=fast;strict</code> in the job file."), [])
        table = "| Flag | What it does |\n|---|---|\n| <code>--on-fail=retry->skip</code> | Sets the order. |\n"
        self.assertEqual(found(table), [])
        self.assertIn("--on-fail=retry->skip", document.parse(table).code)

    def test_strikethrough_is_not_a_tilde(self):
        self.assertEqual(found("- ~~3 tests fail.~~ The fix makes them pass.\n- The run takes ~~40~~ 12 minutes.\n"), [])
        self.assertIn(("fix", "tilde"), found("The call takes ~200 ms."))

    def test_a_holder_mark_in_the_text_is_text(self):
        for text in ("The parser turns each code span into a holder such as \u27e63\u27e7; no rule reads inside it.",
                     "Here the holder \u27e60\u27e7's index points at the wrong item.",
                     "A code span becomes a holder such as \u27e63\u27e7, and no rule reads inside it."):
            with self.subTest(text=text):
                rules.check(document.parse(text))                      # no IndexError
                self.assertEqual(diff(text, text), [])
        f = rules.check(document.parse("The `foo` flag is set, and the value \u27e60\u27e7 is in the log; the job reads it."))[0]
        self.assertIn("the value \u27e60\u27e7 is", f.text)


@unittest.skipUnless(document, "needs markdown-it-py")
class Blocks(unittest.TestCase):
    def test_a_byte_order_mark_is_not_text(self):
        doc = document.parse("\ufeff# Export job fails after the nightly migration on the spool volume\nThe job failed.\n")
        self.assertEqual([b.kind for b in doc.blocks], ["heading", "paragraph"])
        self.assertEqual(document.parse("\ufeff").blocks, [])

    def test_a_rule_at_the_start_is_not_front_matter(self):
        text = "---\n\n## Summary\n\nThe export job isn't retried; the scheduler drops it.\n\n---\n\n## Next steps\n\nRestart the job.\n"
        self.assertEqual(found_lines(text), [("semicolon", 5), ("contraction", 5)])
        self.assertEqual(found("---\ntitle: x\n---\n\nThe text is plain.\n"), [])

    def test_slack_and_jira_text_have_no_front_matter(self):
        text = "---\n*Deploy summary*\nThe deploy isn't done; the migration is still running.\n---\nNext update at 15:00.\n"
        self.assertEqual(found_lines(text, "slack"), [("semicolon", 3), ("contraction", 3)])

    def test_a_long_bold_line_is_not_a_heading(self):
        sentence = ("Do not run the migration on the production database until the nightly backup job has finished "
                    "and the on-call engineer has checked that the restore works.")
        self.assertIn(("fix", "long-sentence"), found(f"## Before you deploy\n\n**{sentence}**\n"))
        paragraph = "Warning: the table locks. The export stops. The API fails. The queue fills. The engineer gets paged."
        self.assertIn(("fix", "long-paragraph"), found(f"**{paragraph}**\n"))
        self.assertTrue(document.parse("**Impact:**\n\nThe job fails.").blocks[0].bold_line)

    def test_each_line_that_starts_with_a_bold_label_is_a_block(self):
        text = ("**Status:** open\n**Owner:** data team  \n**Cause**: the disk on the export worker is full, and nobody\n"
                "deletes the spool files\n**Next step:** move the spool to the data volume\n")
        doc = document.parse(text)
        self.assertEqual([(b.kind, b.line, [s.line for s in b.sentences]) for b in doc.blocks],
                         [("paragraph", 1, [1]), ("paragraph", 2, [2]), ("paragraph", 3, [3]), ("paragraph", 5, [5])])
        self.assertEqual(found(text), [])   # not one sentence of 29 words
        self.assertEqual(found(f"- {text.replace(chr(10), chr(10) + '  ')}"), [])   # the same lines in a list item
        self.assertEqual([b.kind for b in document.parse(f"Run details\n{text}").blocks], ["paragraph"] * 5)

    def test_a_bold_label_after_a_full_stop_stays_in_the_paragraph(self):
        # Markdown shows the lines as one paragraph or one list item, so the check counts all its sentences.
        four = "The export fails each night. Users see stale data. The dashboard is wrong. Sales uses it."
        cases = ((f"{four}\n**Cause:** The disk is full.\n", "paragraph", 5),
                 (f"{four}\n**Note:** {four}\n", "paragraph", 8),
                 (f"**Impact:** {four}\n**Cause:** {four}\n", "paragraph", 8),
                 (f"- The export failed. The disk was full. The job stopped.\n  **Why:** The cache is stale. The index is old.\n",
                  "list item", 5))
        for text, what, n in cases:
            with self.subTest(text=text):
                self.assertEqual(len(document.parse(text).blocks), 1)
                long = [f.text for f in rules.check(document.parse(text)) if f.rule == "long-paragraph"]
                self.assertEqual(len(long), 1)
                self.assertTrue(long[0].startswith(f"{n} sentences, and a {what} has at most 4"), long[0])
        doc = document.parse("**Status:** open.\n**Owner:** data team\n**Due:** Friday\n")   # only a line with no end mark ends a block
        self.assertEqual([[s.shown() for s in b.sentences] for b in doc.blocks], [["Status: open.", "Owner: data team"], ["Due: Friday"]])

    def test_a_bold_label_before_sentences_stays_with_them(self):
        for text in ("**Impact:** The export fails each night. Users see stale data.\n",
                     "**Impact:**\nThe export fails each night. Users see stale data.\n"):
            with self.subTest(text=text):
                doc = document.parse(text)
                self.assertEqual([[s.shown() for s in b.sentences] for b in doc.blocks],
                                 [[text.split(". ")[0].replace("**", "") + ".", "Users see stale data."]])
        # bold text that is not a label, or that is not at the start of a line, does not start a block
        for text in ("The export job of\n**the data team** fails each night.\n", "The owner is **Dana:** she\nruns the job.\n"):
            with self.subTest(text=text):
                self.assertEqual(len(document.parse(text).blocks), 1)

    def test_a_title_line_at_the_start_of_a_paragraph_is_a_heading(self):
        sentence = ("The export job (the nightly one) fails each night when the spool volume on the worker is full, "
                    "and the retry (the second attempt) does not run at all.")   # 25 words
        for title in ("**What happened**", "*What happened*", "WHAT HAPPENED", "**Cause (confirmed)**"):
            with self.subTest(title=title):
                doc = document.parse(f"{title}\n{sentence}\n")
                self.assertEqual([(b.kind, b.line) for b in doc.blocks], [("heading", 1), ("paragraph", 2)])
                self.assertEqual(lengths(f"{title}\n{sentence}\n"), [25])   # the words of the title are not in the sentence
                self.assertEqual(found(f"{title}\n{sentence}\n"), [("check", "asides")])
        doc = document.parse("RUN METADATA\ntask: land\n")   # a title in capital letters needs no capital letter after it
        self.assertEqual([b.kind for b in doc.blocks], ["heading", "paragraph"])
        doc = document.parse("**Summary**\n**Status:** open\n")
        self.assertEqual([b.kind for b in doc.blocks], ["heading", "paragraph"])

    def test_a_line_that_can_wrap_into_a_sentence_is_not_a_title(self):
        for text in ("The job runs until\nMay.\n",                       # plain prose can wrap before a name
                     "**Never restart the worker**\nwhile the job runs.\n",   # the next line does not start a sentence
                     "**Impact:**\nThe export fails.\n",                 # a label with a colon is part of the sentence
                     "**The owner of the job is**\nDana.\n",            # the last word goes on to the next line
                     "OK\nthe deploy is done\n",                         # too few capital letters for a title
                     "*What happened*. The job failed.\nIt stopped.\n"):
            with self.subTest(text=text):
                self.assertNotIn("heading", [b.kind for b in document.parse(text).blocks])

    def test_a_bold_label_with_a_colon_or_an_emoji_around_it_is_a_heading(self):
        for label in ("**Status**:", "🚨 **Impact**", "**Impact** :rotating_light:", ":warning: **Impact:**"):
            with self.subTest(label=label):
                doc = document.parse(f"{label}\n\nThe export job failed at 02:00.\n")
                self.assertEqual([(b.kind, b.bold_line) for b in doc.blocks], [("heading", True), ("paragraph", False)])
        for text in ("**Status**: open\n", "🚨 **Impact** on the export job\n", "**Impact** (the export job)\n"):
            with self.subTest(text=text):   # a label with words after it is a sentence
                self.assertEqual([b.kind for b in document.parse(text).blocks], ["paragraph"])

    def test_the_heading_of_a_label_keeps_its_words_and_not_its_emoji(self):
        body = "\n\nThe export job ran at 02:00.\n"
        for label in ("**Deploy done** :white_check_mark:", ":rocket: **Deploy done**", "✅ **Deploy done**"):
            with self.subTest(label=label):
                self.assertEqual(document.parse(label + body).blocks[0].text(), "Deploy done")
                self.assertEqual(diff("**Deploy done**" + body, label + body), [])   # not a new heading

    def test_a_quotation_does_not_wrap_over_a_label_line(self):
        doc = document.parse('**Note:** "the job\n**Owner:** data team" is a quote.\n')
        self.assertEqual([s.shown() for _, s in doc.sentences()], ['Note: "the job', 'Owner: data team" is a quote.'])

    def test_the_text_in_an_html_block_is_read(self):
        cases = {
            '## Screenshot\n\n<img width="812" alt="Grafana panel" src="https://example.com/a.png">\n'
            "The panel shows that the volume isn't freed; the job stops.\n": 4,
            "<details>\n<summary>Why the job fails</summary>\nThe job isn't retried; the scheduler drops it.\n</details>\n": 3,
            "## What changed\n\n<!-- Describe the change. --> The job isn't retried; this PR adds a retry.\n": 3,
        }
        for text, line in cases.items():
            with self.subTest(text=text):
                self.assertEqual(found_lines(text), [("semicolon", line), ("contraction", line)])
        self.assertEqual(found("<pre>\na; b -> c\n</pre>\n\n<blockquote>\nIt isn't mine; I quote it.\n</blockquote>\n"), [])

    def test_a_span_that_wraps_over_a_line_keeps_the_line_of_each_later_sentence(self):
        cases = {
            "# Export job\n\nRun `make check\nEXPORT_DIR=/var/spool` before you deploy.\nThe job runs at 02:00.\nThe upload isn't retried.\n": 6,
            "The panel ![spool usage for the export\nvolume](https://example.com/p.png) shows 100%.\nThe job stops.\nThe upload isn't retried.\n": 4,
            'The panel <img width="400" alt="usage"\nsrc="https://example.com/p.png"> shows 100%.\nThe job stops.\nThe upload isn\'t retried.\n': 4,
            'The customer wrote "the export is slow and the dashboard\nis down" in the ticket.\nThe job stops.\nThe upload isn\'t retried.\n': 4,
        }
        for text, line in cases.items():
            with self.subTest(text=text):
                self.assertEqual(found_lines(text), [("contraction", line)])


def deep_list(levels, fmt="markdown"):
    """A list with one item at each level, and a paragraph after it."""
    if fmt == "jira":
        items = ["*" * (d + 1) + f" Level {d}: the worker isn't ready." for d in range(levels)]
    else:
        items = ["  " * d + f"- Level {d}: the worker isn't ready." for d in range(levels)]
    return "\n".join(items) + "\n\nThe export job isn't done.\n"


@unittest.skipUnless(document, "needs markdown-it-py")
class DeepLists(unittest.TestCase):
    LEVELS = (document.MAX_NESTING - 1) // 2 if document else 0   # each level of a list takes two

    def test_a_deep_list_is_read(self):
        for fmt in ("markdown", "jira"):
            with self.subTest(fmt=fmt):
                doc = document.parse(deep_list(self.LEVELS, fmt), fmt)
                self.assertEqual(len(doc.blocks), self.LEVELS + 1)
                self.assertEqual(doc.unread, [])

    def test_a_list_too_deep_to_read_names_the_lines_that_it_drops(self):
        for fmt in ("markdown", "jira"):
            with self.subTest(fmt=fmt):
                doc = document.parse(deep_list(self.LEVELS + 2, fmt) + "\n", fmt)
                self.assertEqual(len(doc.blocks), self.LEVELS)    # the parser stops at the item one level too deep
                self.assertEqual(doc.unread, [(self.LEVELS + 1, self.LEVELS + 4)])   # to the last line of text
                finding = rules.not_read(doc)[0]
                self.assertEqual((finding.level, finding.line, finding.rule), ("check", self.LEVELS + 1, "not-read"))

    def test_an_empty_item_at_the_limit_drops_no_text_and_gives_no_finding(self):
        items = deep_list(self.LEVELS).split("\n\n")[0]
        doc = document.parse(items + "\n\n" + "  " * self.LEVELS + "-\n\nThe export job isn't done.\n")
        self.assertEqual((doc.unread, doc.blocks[-1].text()), ([], "The export job isn't done."))

    def test_a_list_too_deep_to_read_drops_the_headings_after_it(self):
        doc = document.parse(deep_list(self.LEVELS + 2) + "\n## Next part\n\nThe import job isn't done.\n")
        self.assertEqual(doc.unread, [(self.LEVELS + 1, self.LEVELS + 8)])   # to the end of the text
        self.assertNotIn("Next part", [b.text() for b in doc.blocks])

    def test_a_list_in_a_block_quote_is_not_read_and_gives_no_finding(self):
        doc = document.parse("> " + deep_list(self.LEVELS + 2).replace("\n", "\n> ") + "\nThe job is done.\n")
        self.assertEqual((doc.unread, [b.text() for b in doc.blocks]), ([], ["The job is done."]))


@unittest.skipUnless(document, "needs markdown-it-py")
class Links(unittest.TestCase):
    def test_an_autolink_or_a_link_named_by_its_url_is_one_link(self):
        url = "https://ci.example.test/build/4521"
        cases = [
            (f"The failed run is <{url}>.", f"The failed run is at {url}.", "markdown"),
            (f"The failed run is <{url}>.", f"The failed run is [build 4521]({url}).", "markdown"),
            (f"See [{url}]({url}) for the log.", f"The log is in [build 4521]({url}).", "markdown"),
            (f"The failed run is <{url}>", f"The failed run is <{url}|build 4521>", "slack"),
            (f"The run failed: <{url}>", f"The run failed. See <{url}|run 42>.", "slack"),
            (f"The failed run is [{url}].", f"The failed run is [build 4521|{url}].", "jira"),
        ]
        for old, new, fmt in cases:
            with self.subTest(old=old, new=new):
                self.assertEqual(document.parse(old, fmt).links, [url])
                self.assertNotIn(("fix", "missing-link"), diff(old, new, fmt))

    def test_a_bare_url_ends_before_the_punctuation_after_it(self):
        url = "https://ci.example.test/build/9"
        for old in (f"The log is at {url}; the job failed.", f"Did the job fail in {url}?", f"The run at {url}: it failed.",
                    f"It is fixed in {url}!", f"The doc says \u201csee {url}\u201d for the design.",
                    f"The board at {url}\u2014the one for exports\u2014shows the spike."):
            with self.subTest(old=old):
                self.assertEqual(document.parse(old).links, [url])
                self.assertNotIn(("fix", "missing-link"), diff(old, f"The log is at {url}."))

    def test_a_bare_url_keeps_its_brackets_and_its_underscores(self):
        for url in ("https://en.wikipedia.org/wiki/Disk_quota_(computing)",
                    "https://github.com/acme/exporter/blob/main/exporter/__init__.py"):
            with self.subTest(url=url):
                old, new = f"The default is in {url} on line 12.", f"The default is on line 12 of [the file]({url})."
                self.assertEqual(document.parse(old).links, [url])
                self.assertEqual(diff(old, new), [])
                self.assertEqual(diff(new, old), [])
        self.assertEqual(document.parse("See (https://example.test/a).").links, ["https://example.test/a"])

    def test_a_link_and_a_bare_url_with_an_encoded_character_are_the_same_link(self):
        for url in ("https://logs.example.test/search?q=service:export|status:error", "https://wiki.example.test/r/\u00fcber-export"):
            with self.subTest(url=url):
                self.assertEqual(diff(f"The query is {url} and it shows 12 errors.", f"The [query]({url}) shows 12 errors."), [])

    def test_a_link_in_html_is_a_link(self):
        old = 'See <a href="https://ci.example.test/build/9">the build</a> for the log.'
        self.assertIn(("fix", "missing-link"), diff(old, "See the build for the log."))
        self.assertEqual(document.parse('<p>See <a href="https://ci.example.test/b?a=1&amp;b=2">it</a>.</p>\n').links,
                         ["https://ci.example.test/b?a=1&b=2"])


@unittest.skipUnless(document, "needs markdown-it-py")
class Numbers(unittest.TestCase):
    def test_a_version_or_a_percentile_is_a_number(self):
        self.assertIn(("fix", "missing-number"), diff("The bug is fixed in v3.2.1 of the client.", "The bug is fixed in the new client."))
        self.assertEqual(len(diff("Upgrade to v2.4.1. The p99 latency is 9 ms.", "Upgrade to v2.5.0. The p95 latency is 9 ms.")), 2)
        self.assertEqual(document.NUMBER.findall("mp3 ipv6 x86 v2 p99"), ["2", "99"])

    def test_a_change_of_sign_is_a_changed_number(self):
        self.assertIn(("fix", "missing-number"), diff("Set the offset to -3 hours.", "Set the offset to 3 hours."))
        self.assertEqual(document.NUMBER.findall("pages 10-20, ISO-8601 and (-4)"), ["10", "20", "8601", "-4"])


if __name__ == "__main__":
    unittest.main()
