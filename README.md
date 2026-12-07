# skills

Agent skills, each in its own folder under `skills/`, with a `SKILL.md` that agent harnesses can load.

## writing-plain-english

The skill is for writing or rewriting text that a person will read without your session. Such text can be a ticket, a pull request description, a review comment, a chat message, a summary, a usage guide or a report. Its readers include people who read English as a second language, and mixed groups such as specialists and managers. In a rewrite, the skill asks the writer to keep the claims of the source.

- `skills/writing-plain-english/` is the skill: `SKILL.md`, its reference file, and `check.py`, the check that it runs. The check needs Python 3.10 or later and the package `markdown-it-py`. With `uv` on the machine, `uv` gets the package.
- `docs/writing-plain-english.md` describes the check and what it does not cover.
- `tests/writing-plain-english/` holds the tests of the check.
- `results/writing-plain-english.md` records the tests of the skill.

The skill was tuned on tickets and issues that agents wrote, and later on invented chat summaries. A model rewrote each ticket with a draft of the skill, and a judge compared each rewrite with its source.

A rewrite changed a claim when a reader who did not see the session would act or believe differently. A change in how sure the reader is also counts. With each of two drafts from 2026-12-04, 1 of 10 rewrites changed a claim.

No writer without the skill rewrote those 10 texts. This test does not compare the skill with no skill.

In the tests on chat summaries, the later drafts of the skill gave summaries with fewer writing faults and fewer unsupported claims. Reader models answered 2 to 3 points fewer questions right with the skill. These tests are too small to show whether that gap is real. `results/writing-plain-english.md` records each test and its limits.

To use it, copy the folder `skills/writing-plain-english` into the skills folder of your harness. Copy only that folder: the tests and the documentation stay here.

Nothing here comes from any organization's private work.
