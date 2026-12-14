"""Tests for the patterns in plainlint/rules.py and the lists in plainlint/words.py.
Run from the root of the repository: uv run --with markdown-it-py python -m unittest discover -s tests/plain-english -p test_rules.py"""
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "plugins", "plain-english", "skills", "plain-english")
sys.path.insert(0, HERE)
try:
    from plainlint import document, rules
except ImportError:   # markdown-it-py is not installed
    document = None


def findings(text, fmt="markdown"):
    return rules.check(document.parse(text, fmt))


def found(text, fmt="markdown"):
    return [(f.level, f.rule) for f in findings(text, fmt)]


def said(text, rule):
    """The text of each finding of one rule."""
    return [f.text for f in findings(text) if f.rule == rule]


@unittest.skipUnless(document, "needs markdown-it-py")
class Words(unittest.TestCase):
    def test_vs_in_capitals_is_a_name(self):
        self.assertEqual(found('Open the repository in VS Code and run the task named "lint".'), [])
        self.assertEqual(found("Install Visual Studio (VS) 2022 on the build host."), [])
        self.assertIn(("fix", "latin"), found("Postgres vs MySQL: Postgres is faster on this query."))

    def test_latin_with_a_missing_full_stop(self):
        for text, full in (("Use a managed queue (e.g SQS) for the retries.", '"for example"'),
                           ("The loader reads CSV, JSON, Parquet etc and drops the rest.", "the items by name"),
                           ("The value is in seconds, ie the timeout is 30 s.", '"that is"'),
                           ("Use a managed queue, eg. SQS, for the retries.", '"for example"')):
            with self.subTest(text=text):
                self.assertEqual(len(said(text, "latin")), 1)
                self.assertIn("write " + full, said(text, "latin")[0])
        self.assertEqual(found("Edit /etc/hosts on the host. IE11 and ETC are names."), [])

    def test_more_contractions_with_s(self):
        for text, full in (("Who's on call this week?", "who is"), ("Where's the runbook?", "where is"),
                           ("How's the backfill going?", "how is"), ("She's the owner of the schema.", "she is")):
            with self.subTest(text=text):
                self.assertEqual(said(text, "contraction"), [f'"{text[:text.index(" ")]}": write "{full}".'])
        self.assertEqual(found("The job's config sets the retry count to 3."), [])

    def test_lets_encrypt_is_a_name(self):
        self.assertEqual(found("The certificate renews through Let's Encrypt every 60 days."), [])
        self.assertIn(("fix", "contraction"), found("Let's encrypt the disk."))

    def test_s_and_d_can_stand_for_has_and_had(self):
        self.assertEqual(said("It's been failing since the migration.", "contraction"), ['"It\'s": write "It has".'])
        self.assertEqual(said("They'd already merged the fix.", "contraction"), ['"They\'d": write "They had".'])
        self.assertEqual(said("It's a guess.", "contraction"), ['"It\'s": write "it is".'])
        self.assertEqual(said("They'd need a key.", "contraction"), ['"They\'d": write "They would".'])

    def test_a_contraction_with_no_one_expansion(self):
        self.assertEqual(said("That ain't the cause.", "contraction"), ['"ain\'t": write the words in full.'])

    def test_a_question_that_starts_with_a_negative_contraction(self):
        # The Words table of SKILL.md: "Isn't the job running?" becomes "Is the job running?", with no "not".
        # The example is the question of the text itself, up to the end of its clause.
        for text, c, word, example in (
                ("Isn't the job running?", "Isn't", "Is", "Is the job running?"),
                ("Doesn't the export retry?", "Doesn't", "Does", "Does the export retry?"),
                ("Can't the worker retry?", "Can't", "Can", "Can the worker retry?"),
                ("Won't the job retry?", "Won't", "Will", "Will the job retry?"),
                ("Aren’t the tests green?", "Aren’t", "Are", "Are the tests green?"),
                ("But isn't the job running?", "isn't", "is", "is the job running?"),
                ("(Shouldn't the export retry?)", "Shouldn't", "Should", "Should the export retry?"),
                ("Isn't it running?", "Isn't", "Is", "Is it running?"),
                ("Isn't there a retry?", "Isn't", "Is", "Is there a retry?"),
                ("Don't you see the key?", "Don't", "Do", "Do you see the key?"),
                ("If it fails, doesn't the worker retry?", "doesn't", "does", "does the worker retry?"),
                ("The fix works, but isn't it slow?", "isn't", "is", "is it slow?"),
                ("Doesn't the job write `out.csv`?", "Doesn't", "Does", "Does the job write `out.csv`?"),
                ("Doesn't the export job that runs at night retry each table that failed?", "Doesn't", "Does",
                 "Does the export job that runs at night retry each table…")):
            with self.subTest(text=text):
                self.assertEqual(said(text, "contraction"),
                                 [f'"{c}": write "{word}", with no "not" in the question ("{example}").'])
        self.assertEqual(said("Ain't the job done?", "contraction"),
                         ['"Ain\'t": write the question with no "not" ("Is the job running?").'])
        self.assertEqual(said("Isn't the job running, and doesn't it retry?", "contraction"),
                         ['"Isn\'t": write "Is", with no "not" in the question ("Is the job running?").',
                          '"doesn\'t": write "does", with no "not" in the question ("does it retry?").'])

    def test_a_negative_contraction_that_does_not_start_a_question(self):
        # With no subject right after the contraction, the "not" stays: a short question, or an order with a question after it.
        for text, c, full in (("The job isn't running.", "isn't", "is not"), ("Don't restart the job.", "Don't", "Do not"),
                              ("Isn't it odd that the job stops.", "Isn't", "Is not"),
                              ("Can't find the setting?", "Can't", "cannot"), ("Don't have an account?", "Don't", "Do not"),
                              ("Didn't get the email?", "Didn't", "Did not"), ("## Can't log in?", "Can't", "cannot"),
                              ("Won't fix?", "Won't", "will not"), ("Doesn't work?", "Doesn't", "Does not"),
                              ("Haven't run the tests yet?", "Haven't", "Have not"),
                              ("Don't have an account? Sign up first.", "Don't", "Do not"),
                              ("Don't merge this yet, right?", "Don't", "Do not"), ("Don't forget the tests, OK?", "Don't", "Do not"),
                              ("Don't restart the job, okay?", "Don't", "Do not"),
                              ("Don't ignore the prompt (Overwrite?)", "Don't", "Do not"),
                              ("Don't type 'y' at the prompt 'Overwrite?'", "Don't", "Do not"),
                              # a name or code can be a verb, so it does not count as a subject
                              ("Can't Sign In?", "Can't", "cannot"), ("Can't SSH into the host?", "Can't", "cannot"),
                              ("Can't `git push`?", "Can't", "cannot"),
                              # after a comma or "and", a form of "be" can start a second verb
                              ("So the job runs but isn't the bottleneck?", "isn't", "is not"),
                              ("What isn't the cause?", "isn't", "is not"), ("How come the job isn't running?", "isn't", "is not")):
            with self.subTest(text=text):
                self.assertEqual(said(text, "contraction"), [f'"{c}": write "{full}".'])

    def test_a_question_that_starts_with_why_keeps_its_not(self):
        # With no "not", "Why isn't the job running?" asks the opposite.
        for text, c, word in (("Why isn't the job running?", "isn't", "is"), ("Why doesn't the job retry?", "doesn't", "does"),
                              ("Why can't I log in?", "can't", "can"), ("So when won't the job retry?", "won't", "will")):
            with self.subTest(text=text):
                self.assertEqual(said(text, "contraction"),
                                 [f'"{c}": write "{word}", and put "not" after the subject ("Why is the job not running?").'])

    def test_a_question_at_the_end_of_a_statement(self):
        for text, tag in (("The job is running, isn't it?", "isn't it"), ("You merged the fix, didn't you?", "didn't you"),
                          ("Is it the cache, or isn't it?", "isn't it")):
            with self.subTest(text=text):
                self.assertEqual(said(text, "contraction"),
                                 [f'"{tag.split()[0]}": write the question with no "{tag}" at the end ("Is the job running?").'])

    def test_other_arrows(self):
        for arrow in ("-->", "==>", "⟶", "➜", "<-", "←"):
            with self.subTest(arrow=arrow):
                self.assertEqual(said(f"Disk full {arrow} upload stopped.", "arrow"), [f'"{arrow}": write the verb in words '
                                                                                     '("When the disk is full, the upload stops.").'])
        self.assertEqual(found("If m == 1, the loop exits, and if m >= 2, it retries. The score is 7.8e-3, and x <= y holds. "
                               "The link a <-> b holds."), [])

    def test_an_arrow_in_a_path_in_a_menu_is_not_a_verb(self):
        hint = ": if this is a path in a menu, it can stay. If an arrow stands for a verb, write the verb in words."
        for text, path in (("Select Settings → Billing → Usage.", "Settings → Billing → Usage"),
                           ("Open File -> Export.", "File -> Export"),
                           ("Click **Settings** → **Billing** and copy the key.", "Settings → Billing"),
                           ("Turn on the limit (Settings → Billing).", "Settings → Billing"),
                           ("Go to Settings → Developer settings → Personal access tokens, and create a token.",
                            "Settings → Developer settings → Personal access tokens"),
                           ("Open Settings → Privacy & Security → Full Disk Access.", "Settings → Privacy & Security → Full Disk Access"),
                           # a path that a verb or a pronoun follows, or that is the subject of the sentence
                           ("The Settings → Billing page shows the usage.", "Settings → Billing"),
                           ("Settings → Billing lists each invoice.", "Settings → Billing"),
                           ("If Settings → Billing is empty, add a card.", "Settings → Billing"),
                           ("Settings → Billing has the key.", "Settings → Billing"),
                           ("Under Settings → Billing you can see the key.", "Settings → Billing"),
                           ("Open Settings → Advanced.", "Settings → Advanced")):
            with self.subTest(text=text):
                self.assertEqual(found(text), [("check", "arrow")])
                self.assertEqual(said(text, "arrow"), [f'"{path}"{hint}'])
        self.assertEqual(found("Open File > Export."), [])
        # two paths with words between them are two paths
        self.assertEqual(said("Open Settings → Billing and go to Account → Keys.", "arrow"),
                         [f'"Settings → Billing"{hint}', f'"Account → Keys"{hint}'])
        text = "Open Settings → Billing and copy the key from Account → Keys."
        self.assertEqual(sorted(found(text)), [("check", "arrow"), ("fix", "arrow")])
        self.assertIn(f'"Settings → Billing"{hint}', said(text, "arrow"))

    def test_an_arrow_used_as_a_verb_next_to_a_name(self):
        # Names alone do not show a path in a menu. With no sign of one, such as "Open" before it, an arrow gets the fix.
        fix = 'write the verb in words ("When the disk is full, the upload stops.").'
        for text in ("Disk full → upload stopped.", "Disk full → Upload stopped.", "Job failed → Retry.",
                     "The disk is full → Upload stops.", "Rename `old` → `new` in the config.", "The version went from v1 → v2.",
                     "Settings ← Billing.", "Cache miss → Database read takes about 40 ms.",
                     "Disk fills → Upload stops.", "Disk full → Upload stops.", "Job fails → Alert fires.",
                     "CPU spikes → Pod restarts.", "Timeout → Retry.", "Cache miss → DB query.", "Restart → Fixed.",
                     "Retry → Success.", "High load → More pods.", "Set the flag → Restart the pod.",
                     "Deploy → Rollback → Postmortem.", "Build → Test → Deploy.", "Pending → Running → Done.",
                     "Merge PR → CI runs → Deploy.", "Q3 → Q4 revenue rose.",
                     # a name has no number, even after a word such as "In"
                     "Upgrade Python 3.11 → Python 3.12.", "Upgrade Node 18 → Node 20.", "Step 1 → Step 2.",
                     "Latency went from P99 → P50.", "The version went from V1 → V2.", "Revenue: Q3 → Q4.",
                     "In Q3 → Q4, revenue rose."):
            with self.subTest(text=text):
                arrow = "←" if "←" in text else "→"
                self.assertEqual(said(text, "arrow"), [f'"{arrow}": {fix}'])   # the check shows equal findings of a line once
        text = "Open Settings → Billing, and if the disk is full → raise the quota."
        self.assertEqual(sorted(found(text)), [("check", "arrow"), ("fix", "arrow")])


@unittest.skipUnless(document, "needs markdown-it-py")
class Per(unittest.TestCase):
    def test_per_stays_in_a_unit_or_a_rate(self):
        for text in ("The consumer handles 12,000 events per ms at peak.", "The upload runs at 40 MB per s.",
                     "BigQuery bills $5 per TB scanned.", "The broker accepts 500 messages per sec.",
                     "The error budget is 1 failure per 1,000 requests.",
                     "The dashboard shows the requests-per-second rate for each region."):
            with self.subTest(text=text):
                self.assertEqual(found(text), [])
        self.assertIn(("fix", "per"), found("Each node gets 2 GiB per pod."))
        self.assertIn(("fix", "per"), found("The plan has per-second billing."))

    def test_per_in_a_latin_phrase(self):
        self.assertEqual(said("The cost per capita is low.", "latin"), ['"per capita": write "for each person".'])
        self.assertEqual(said("The fee per annum is 300 dollars.", "latin"), ['"per annum": write "each year".'])
        self.assertEqual(said("The per-capita cost is low.", "latin"), ['"per-capita": write "for each person", after the noun.'])
        self.assertEqual(found("The cost per se is not the problem."), [("check", "latin")])
        self.assertEqual(said("The cost per se is not the problem.", "latin"),
                         ['"per se": write what it means in plain words, such as "by itself".'])
        for text in ("The cost per capita is low.", "The fee per annum is 300 dollars.", "The cost per se is not the problem."):
            with self.subTest(text=text):
                self.assertEqual(said(text, "per"), [])

    def test_per_outside_a_latin_phrase_keeps_its_fix(self):
        self.assertEqual(said("Set a limit per job.", "per"),
                         ['"per job": write "for each job". If "per" means "as the job says", name the source in words.'])
        self.assertEqual(said("As per the design note, the job retries.", "per"),
                         ['"As per the": name the source in words ("as the design note says").'])
        self.assertEqual(said("Set a per-job limit.", "per"),
                         ['"per-job": write "for each job", after the noun ("a limit for each job").'])

    def test_per_before_a_code_span(self):
        self.assertEqual(said("Set a limit of 1 lock per `tenant_id` in the scheduler.", "per"),
                         ['"per `tenant_id`": write "for each `tenant_id`". If "per" means "as the `tenant_id` says", '
                          'name the source in words.'])


@unittest.skipUnless(document, "needs markdown-it-py")
class Tilde(unittest.TestCase):
    def test_struck_through_text_is_not_about(self):
        self.assertEqual(found("~~3 failing tests~~ All tests pass now."), [])
        self.assertEqual(found("~3 failing tests~ All tests pass now.", "slack"), [])
        self.assertIn(("fix", "tilde"), found("~~old~~ The export takes ~200 ms."))

    def test_a_tilde_before_a_currency_sign(self):
        self.assertEqual(said("The new cluster adds ~$1,200 a month to the bill.", "tilde"), ['"~$1,200": write "about $1,200".'])
        self.assertEqual(said("The old plan cost ~€300 a month.", "tilde"), ['"~€300": write "about €300".'])
        self.assertEqual(said("The bill grows by ~ $300 a month.", "tilde"), ['"~ $300": write "about $300".'])


@unittest.skipUnless(document, "needs markdown-it-py")
class Phrases(unittest.TestCase):
    def test_a_line_break_does_not_hide_a_phrase(self):
        text = ("The export job fails on the first run after each migration. We need to look\ninto the quota before the "
                "next release, as discussed\nin the standup. The retry wrapper is a footgun, and the fix is low-hanging\n"
                "fruit.\n")
        one_line = text.rstrip("\n").replace("\n", " ")
        self.assertEqual(found(text), found(one_line))
        self.assertIn('"look into": write one verb, such as "investigate".', said(text, "phrasal-verb"))
        self.assertIn('"low-hanging fruit": write a common word with its literal meaning.', said(text, "idiom"))

    def test_an_idiom_with_hyphens(self):
        for text in ("The exporter has out-of-the-box support for S3.", "The worker builds the manifest on-the-fly.",
                     "Only the happy-path tests run in CI.", "The fix is low hanging fruit for the next sprint."):
            with self.subTest(text=text):
                self.assertIn(("check", "idiom"), found(text))

    def test_a_phrasal_verb_with_an_unusual_capital_does_not_stop_the_check(self):
        for text in ("PLEASE LOOK İNTO THE FAILED EXPORT.", "The team will fınd out why the job fails.",
                     "The team lookſ into the failure."):
            with self.subTest(text=text):
                self.assertEqual(found(text), [("check", "phrasal-verb")])
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "dotted.md")
            with open(path, "w", encoding="utf-8") as f:
                f.write("CUSTOMER ACME: WE WILL FİND OUT WHY THE JOB FAILS.\n")
            r = subprocess.run([sys.executable, os.path.join(HERE, "check.py"), "--counts", path], capture_output=True, text=True)
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        self.assertNotIn("FİND", r.stdout)

    def test_an_ing_word_in_a_list_is_not_a_result(self):
        for text in ("Deploy the fix to dev, staging and production.", "Each job is queued, pending or running.",
                     "The service exposes metrics, logging and tracing."):
            with self.subTest(text=text):
                self.assertEqual(found(text), [])
        self.assertEqual(said("The deploy changed the key, thereby making the cache stale.", "ing-clause"),
                         ['", thereby making": if this is a result, give it its own sentence with a subject.'])
        self.assertIn(("check", "ing-clause"), found("The deploy changed the key, making the cache stale."))

    def test_above_or_below_a_number_is_not_a_reference(self):
        for text in ("Keep the heap below 4 GB on each worker.", "The alert fires when the rate stays above 5% for 10 minutes.",
                     "Set the threshold above 0.9 for the canary."):
            with self.subTest(text=text):
                self.assertEqual(found(text), [])
        self.assertIn(("check", "session-ref"), found("Apply the fix above to the worker."))

    def test_more_references_to_other_parts_of_the_text(self):
        for text in ("As shown above, the export fails at 02:00.", "Apply the steps outlined below to each worker.",
                     "As stated earlier, the quota override is missing."):
            with self.subTest(text=text):
                self.assertEqual(found(text), [("check", "session-ref")])


@unittest.skipUnless(document, "needs markdown-it-py")
class Sentences(unittest.TestCase):
    def test_a_pronoun_after_so_but_and_or_then(self):
        for text, start in (("The override was dropped. So this is the cause.", "this is"),
                            ("The export job runs every night. But it has no owner.", "it has"),
                            ("The retry limit is zero. And that means each failure is final.", "that means")):
            with self.subTest(text=text):
                self.assertEqual([t[:len(start) + 2] for t in said(text, "pronoun-start")], [f'"{start}"'])
        self.assertEqual(found("The job is slow. But it is not known whether a restart helps."), [])
        self.assertEqual(found("IT is responsible for the laptops."), [])

    def test_that_is_with_a_comma_is_the_plain_form_of_ie(self):
        # The Words table changes "i.e." to "that is". A hint there would undo the change.
        self.assertEqual(found("The job reads the hard limit. That is, it reads the limit in the config file."), [])
        self.assertEqual(found("The job reads the hard limit. So that is, in short, the limit in the config file."), [])
        self.assertEqual([t[:9] for t in said("The limit is low. That is a problem.", "pronoun-start")], ['"That is"'])

    def test_a_bold_paragraph_gets_the_length_rules(self):
        sentence = ("Do not merge this pull request until the schema migration in #4410 has finished in all three regions "
                    "and the backfill job has caught up with the live orders table.")
        text = f"## Before you merge\n\n**{sentence}**\n\nThe rest of the change is ready for review.\n"
        self.assertEqual([(f.level, f.line, f.rule) for f in findings(text)], [("fix", 3, "long-sentence")])
        self.assertIn(("fix", "long-paragraph"), found("**" + ("The job is here. " * 5).strip() + "**"))
        self.assertEqual(found("**Impact:**\n\nThe export fails."), [])   # a short bold label is still a heading


if __name__ == "__main__":
    unittest.main()
