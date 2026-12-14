"""Cases from the review of the bug fixes on a corpus of real texts (2026-12-06)."""
import os
import sys
import unittest

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "plugins", "plain-english", "skills", "plain-english")
sys.path.insert(0, HERE)
try:
    from plainlint import document, rules
except ImportError:          # markdown-it-py is missing
    document = None


def findings(text):
    return [(f.rule, f.line) for f in rules.check(document.parse(text))]


@unittest.skipUnless(document, "needs markdown-it-py")
class Regressions(unittest.TestCase):
    def test_a_dummy_it_after_so_is_not_a_pronoun_hint(self):
        self.assertEqual(findings("The run failed twice. So it is not confirmed that the window causes the growth."), [])

    def test_a_pronoun_after_so_is_still_a_hint(self):
        self.assertIn(("pronoun-start", 1), findings("The fix holds. So it needs a test."))

    def test_the_earlier_before_a_number_is_a_session_reference(self):
        self.assertIn(("session-ref", 1), findings("This is the first check, and the earlier 12/12 only set the rate."))

    def test_below_before_a_number_is_a_comparison(self):
        self.assertEqual(findings("Keep the heap below 4 GB."), [])

    def test_a_bold_label_of_twelve_words_is_a_heading(self):
        text = "*For engineers who train and evaluate models, and for readers of dashboards:*\n\n- The dashboard is late.\n"
        self.assertEqual(findings(text), [])

    def test_a_bold_sentence_over_the_limit_is_still_checked(self):
        text = ("**This bold line is one long sentence that goes on and on with more and more words until it is "
                "well over the limit of twenty five words.**\n")
        self.assertIn(("long-sentence", 1), findings(text))

    def test_an_excerpt_is_on_one_line(self):
        text = "RUN METADATA\ntask: land (both runs)\nland copies uploads from the bucket (AWS account\nfleet-upload) to the raw bucket.\n"
        shown = [f.text for f in rules.check(document.parse(text)) if f.rule == "asides"]
        self.assertEqual(len(shown), 1)
        self.assertNotIn("\n", shown[0])

    def test_a_plural_suffix_is_not_an_aside(self):
        d = document.parse("The worker(s) restart the job(s) after the deploy.")
        self.assertEqual([s.words() for _, s in d.sentences("paragraph")], [8])


if __name__ == "__main__":
    unittest.main()
