"""Tests for check.py and plainlint. Run from the root of the repository: uv run --with markdown-it-py python -m unittest discover -s tests/plain-english -p test_check.py"""
import os
import shutil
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


def found(text):
    return [(f.level, f.rule) for f in rules.check(document.parse(text))]


def diff(old, new):
    return [(f.level, f.rule) for f in compare.check(document.parse(old), document.parse(new))]


@unittest.skipUnless(document, "needs markdown-it-py")
class OneText(unittest.TestCase):
    def test_each_fix_rule_fires_on_its_pattern(self):
        cases = {
            "semicolon": "The disk filled; the upload stopped.",
            "arrow": "Disk full → upload stopped.",
            "contraction": "The job isn't running.",
            "latin": "Use a small file, e.g. the log.",
            "tilde": "The call takes ~200 ms.",
            "per": "Each run has a per-job limit.",
            "code-possessive": "Read `run_job`'s return value.",
            "long-sentence": "The " + "very " * 25 + "long sentence ends here.",
            "long-paragraph": "One. Two. Three. Four. Five.".replace(".", " thing is here."),
        }
        for rule, text in cases.items():
            with self.subTest(rule=rule):
                self.assertIn(("fix", rule), found(text))

    def test_each_hint_fires_on_its_pattern(self):
        cases = {
            "pronoun-start": "The limit is low. This is a problem.",
            "ing-clause": "The deploy changed the key, making the cache stale.",
            "session-ref": "Apply the fix above to the worker.",
            "phrasal-verb": "We will look into the failure.",
            "idiom": "That flag is a footgun.",
            "asides": "The job (the nightly one) failed (again) today.",
        }
        for rule, text in cases.items():
            with self.subTest(rule=rule):
                self.assertIn(("check", rule), found(text))

    def test_plain_text_has_no_finding(self):
        text = ("# Export job\n\nThe export job has failed at about 02:00 since the nightly migration.\n\n"
                "- `deploy.log` shows that the disk is full.\n- The scheduler holds each new job.\n")
        self.assertEqual(found(text), [])

    def test_text_that_stays_as_written_is_not_read(self):
        for text in ('The log says "the job isn\'t running; retry".',      # a quotation
                     "Run `a; b -> c` on the host.",                        # a code span
                     "> The job isn't running; ~5 jobs wait.",              # a block quote
                     "```\nx; y -> z\n```",                                 # a code block
                     "---\ndescription: it isn't; e.g. this\n---\n\nThe text is plain."):   # frontmatter
            with self.subTest(text=text):
                self.assertEqual(found(text), [])

    def test_per_stays_in_a_unit(self):
        self.assertEqual(found("The service takes 40 requests per second."), [])
        self.assertIn(("fix", "per"), found("The limit is two retries per job."))
        self.assertIn(("fix", "per"), found("The cache is cold, per the design note."))

    def test_a_dummy_it_is_not_a_pronoun_start(self):
        self.assertEqual(found("It is not known whether a restart clears the queue."), [])

    def test_word_count_follows_ste_rules_8_5_to_8_7(self):
        s = document.parse('Clean `the/long/path --with flags` with a soap-and-water solution (see the note in 7.0) and "the quoted words".').blocks[0].sentences[0]
        self.assertEqual(s.words(), 9)   # code, the hyphenated group, the aside and the quotation count as one word each

    def test_a_marker_does_not_end_a_sentence(self):
        doc = document.parse("**3. Failure cases.** The parser loses data.")
        self.assertEqual(len(doc.blocks[0].sentences), 2)

    def test_a_table_cell_and_a_heading_get_the_word_rules_but_not_the_length_rules(self):
        self.assertIn(("fix", "contraction"), found("| a | b |\n|---|---|\n| can't | x |\n"))
        self.assertIn(("fix", "per"), found("## Per-job limit\n"))
        self.assertEqual(found("# " + "word " * 40), [])

    def test_a_finding_has_the_line_of_its_sentence(self):
        f = rules.check(document.parse("---\nname: x\n---\n\nThe first line is plain.\nThe job isn't running.\n"))[0]
        self.assertEqual(f.line, 6)


@unittest.skipUnless(document, "needs markdown-it-py")
class Rewrite(unittest.TestCase):
    OLD = ("The job may fail if the disk is full, but only on `/var/spool`. "
           "See [the log](https://example.test/log). It ran 3 times.")

    def test_an_equal_rewrite_has_no_finding(self):
        self.assertEqual(diff(self.OLD, self.OLD), [])

    def test_a_lost_code_span_number_or_link_is_a_fix(self):
        new = "The job may fail if the disk is full, but only on the spool."
        self.assertEqual({r for lvl, r in diff(self.OLD, new) if lvl == "fix"}, {"missing-code", "missing-number", "missing-link"})

    def test_code_that_lost_its_backticks_says_so(self):
        f = compare.check(document.parse("Set `maxItems` to 5."), document.parse("Set maxItems to 5."))[0]
        self.assertIn("no backticks", f.text)

    def test_a_lost_hedge_condition_or_negation_is_a_hint(self):
        got = diff("The job may fail if the disk is full. It does not retry.", "The job fails. It retries.")
        self.assertEqual({r for _, r in got}, {"fewer-hedges", "fewer-conditions", "fewer-negations"})
        self.assertTrue(all(lvl == "check" for lvl, _ in got))

    def test_a_changed_link_word_of_the_same_kind_is_not_a_finding(self):
        self.assertEqual(diff("The job failed since the disk was full.", "The job failed because the disk was full."), [])

    def test_a_new_link_word_is_a_hint(self):
        self.assertIn(("check", "more-link-words"), diff("The disk filled. The upload stopped.", "The disk filled. So the upload stopped."))

    def test_a_heading_that_the_source_does_not_have_is_a_hint(self):
        old = "The job fails. Done when the test passes."
        self.assertIn(("check", "new-heading"), diff(old, "## Links\n\nThe job fails.\n\n**Done when**\n\nThe test passes."))
        self.assertNotIn(("check", "new-heading"), diff(old, "**Done when**\n\nThe job fails. The test passes."))

    def test_a_much_longer_rewrite_is_a_hint(self):
        self.assertIn(("check", "longer"), diff("The job fails at night.", "The job fails at night. " * 2))


@unittest.skipUnless(document, "needs markdown-it-py")
class CommandLine(unittest.TestCase):
    def run_check(self, *texts, flags=()):
        with tempfile.TemporaryDirectory() as d:
            paths = []
            for i, t in enumerate(texts):
                paths.append(os.path.join(d, f"{i}.md"))
                with open(paths[-1], "w", encoding="utf-8") as f:
                    f.write(t)
            return subprocess.run([sys.executable, os.path.join(HERE, "check.py"), *flags, *paths], capture_output=True, text=True)

    def test_exit_status(self):
        self.assertEqual(self.run_check("The text is plain.").returncode, 0)
        self.assertEqual(self.run_check("The limit is low. This is a hint only.").returncode, 0)
        self.assertEqual(self.run_check("The job isn't running.").returncode, 1)
        self.assertEqual(self.run_check("Set `x` to 5.", "Set the value.").returncode, 1)
        self.assertEqual(subprocess.run([sys.executable, os.path.join(HERE, "check.py")], capture_output=True).returncode, 2)

    def test_etc_that_the_source_has_is_a_hint_in_a_rewrite(self):
        new = "Check the disk, the quota, etc. first."
        alone, rewrite = self.run_check(new), self.run_check("Check the disk, the quota, etc. before you deploy.", new)
        self.assertEqual((alone.returncode, rewrite.returncode), (1, 0))
        self.assertRegex(alone.stdout, r'fix +L1 +latin +"etc\.": write the items by name\.')
        self.assertRegex(rewrite.stdout, r'check +L1 +latin +"etc\.": the source has it too\.')
        more = self.run_check("Check the disk etc.", "Check the disk etc. Then check the quota, the logs, etc.")   # one line
        self.assertEqual(more.returncode, 1)
        self.assertRegex(more.stdout, r'fix +L1 +latin +"etc\.": write the items by name\.')

    def test_a_finding_names_its_line_and_its_fix(self):
        out = self.run_check("The job isn't running.").stdout
        self.assertIn("1 to fix, 0 to check", out)
        self.assertRegex(out, r'fix +L1 +contraction +"isn\'t": write "is not"\.')

    def test_counts_show_no_text_of_the_document(self):
        out = self.run_check("The secret job isn't running. This is bad.", flags=["--counts"]).stdout
        self.assertIn("contraction", out)
        self.assertNotIn("secret", out.replace("0.md", ""))
        self.assertNotIn("isn't", out)

    def test_counts_give_the_word_counts_of_the_longer_finding(self):
        old = "# Export job\n\nThe export job failed at 02:00. The disk was full.\n"
        new = ("# Export job\n\n| Step | State |\n|------|-------|\n| export | failed |\n\n"
               "- The export job failed at 02:00.\n- The disk was full.\n\n```bash\ndf -h /var/spool\n```\n")
        self.assertRegex(self.run_check(old, new).stdout, r"longer +20 words, and the source has 12 ")
        out = self.run_check(old, new, flags=["--counts"]).stdout
        self.assertIn("; 20 words, 2 sentences", out)     # a list mark, a table rule or a fence is not a word
        self.assertIn("source: 12 words", out)

    def test_a_list_too_deep_to_read_gives_a_check_finding(self):
        levels = document.MAX_NESTING // 2 + 1
        deep = "\n".join("  " * d + "- The worker is ready." for d in range(levels)) + "\n\nThe job isn't done.\n"
        own = self.run_check(deep)
        self.assertEqual(own.returncode, 0)    # the contraction after the list is not read
        self.assertRegex(own.stdout, rf"check +L{levels - 1} +not-read +The check did not read lines {levels - 1} to {levels + 2}, ")
        rewrite = self.run_check(deep, "The worker is ready.\n")
        self.assertIn(f"did not read lines {levels - 1} to {levels + 2} of the source,", rewrite.stdout)

    def test_json_has_the_findings_and_the_sentence_lengths(self):
        import json
        d = json.loads(self.run_check("The job isn't running. The limit is low.", flags=["--json"]).stdout)
        self.assertEqual((d["fix"], d["check"]), (1, 0))
        self.assertEqual(d["sentence_lengths"], [4, 4])
        self.assertEqual(d["findings"][0]["rule"], "contraction")

    def test_slack_text_has_one_block_for_each_line(self):
        import json
        text = "*Status:*\n:red_circle: The job stopped at 04:31\nThe retry passed.\n• The data is complete.\n"
        plain = json.loads(self.run_check(text, flags=["--json"]).stdout)
        slack = json.loads(self.run_check(text, flags=["--format", "slack", "--json"]).stdout)
        self.assertEqual(len(plain["sentence_lengths"]), 1)       # Markdown joins the lines of a paragraph
        self.assertEqual(slack["sentence_lengths"], [6, 3, 4])    # the label line is a heading

    def test_a_finding_in_slack_text_names_the_line_of_the_text(self):
        out = self.run_check("The job stopped.\nThe retry passed.\nThe job isn't running.", flags=["--format=slack"]).stdout
        self.assertRegex(out, r"fix +L3 +contraction")

    def test_slack_marks(self):
        out = self.run_check("See <https://example.com/run|the run page>; it is *not* done.\n```\na; b\n```", flags=["--format", "slack"]).stdout
        self.assertEqual(out.count("semicolon"), 1)               # the code block is not read
        self.assertNotIn("example.com", out)

    def test_jira_text(self):
        import json
        text = ("h2. Cause\n\nThe job *isn't* running.\nThe value of {{max_jobs}} is 5.\n"
                "{code:java}\nint a; int b;\n{code}\n* The disk is full.\n** The spool is on that disk.\n"
                "# Restart the job.\n||Name||State||\n|spool|full|\n[the run|https://example.com/run]\n")
        d = json.loads(self.run_check(text, flags=["--format", "jira", "--json"]).stdout)
        rules = [(f["rule"], f["line"]) for f in d["findings"]]
        self.assertEqual(rules, [("contraction", 3)])             # no semicolon finding from the code block
        self.assertEqual(d["sentence_lengths"], [4, 6, 4, 6, 3, 2])   # the two sentences, the three list items, the link

    def test_an_unknown_format_is_a_usage_error(self):
        out = self.run_check("The text is plain.", flags=["--format", "bbcode"])
        self.assertEqual(out.returncode, 2)
        self.assertIn("formats: markdown, slack, jira", out.stderr)

    def test_the_check_runs_in_isolated_mode(self):
        with tempfile.TemporaryDirectory() as d:
            new = os.path.join(d, "new.md")
            with open(new, "w", encoding="utf-8") as f:
                f.write("The job isn't running.")
            r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "check.py"), new], capture_output=True, text=True, cwd=d)
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("1 to fix", r.stdout)

    def bare(self, path):
        """Run check.py with a Python that cannot import markdown-it-py (-S: no site-packages)."""
        with tempfile.TemporaryDirectory() as d:
            new = os.path.join(d, "new.md")
            with open(new, "w", encoding="utf-8") as f:
                f.write("The job isn't running.")
            env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "VIRTUAL_ENV")}
            return subprocess.run([sys.executable, "-S", os.path.join(HERE, "check.py"), new],
                                  capture_output=True, text=True, env=dict(env, PATH=path))

    def test_with_no_dependency_and_no_uv_the_check_says_that_it_did_not_run(self):
        r = self.bare("/usr/bin:/bin")
        self.assertEqual(r.returncode, 2)
        self.assertIn("did not run", r.stderr)
        self.assertEqual(r.stdout, "")

    @unittest.skipUnless(shutil.which("uv"), "needs uv")
    def test_with_no_dependency_the_check_runs_itself_under_uv(self):
        r = self.bare(os.environ["PATH"])
        self.assertEqual(r.returncode, 1)
        self.assertIn("1 to fix", r.stdout)


if __name__ == "__main__":
    unittest.main()
