# skills

Agent skills, each in its own folder under `skills/`, with a `SKILL.md` that agent harnesses can load.

## writing-plain-english

The skill is for writing or rewriting text that a person will read without your session. Such text can be a ticket, a pull request description, a review comment, a chat message, a summary, a usage guide or a report. Its readers include people who read English as a second language, and mixed groups such as specialists and managers. In a rewrite, the skill asks the writer to keep the claims of the source.

- `skills/writing-plain-english/` is the skill: `SKILL.md`, its reference file, and `check.py`, the check that it runs. The check needs Python 3.10 or later and the package `markdown-it-py`. With `uv` on the machine, `uv` gets the package.
- `docs/writing-plain-english.md` describes the check and what it does not cover.
- `tests/writing-plain-english/` holds the tests of the check.
- `results/writing-plain-english.md` records the tests of the skill.

The skill was tuned on tickets and issues that agents wrote, and later on invented chat summaries. A model rewrote each ticket with a draft of the skill, and a judge compared each rewrite with its source.

A rewrite changed a claim when a reader who did not see the session would act or believe differently. A change in how sure the reader is also counts. With each of two drafts, 1 of 10 rewrites changed a claim. The drafts were tuned on these same 10 tickets.

No writer without the skill rewrote those 10 texts. This test does not compare the skill with no skill.

In the tests on chat summaries, the later drafts of the skill gave summaries with fewer writing faults and fewer unsupported claims. But the skill was tuned on the same cases, and on the faults that the judge looks for.

Reader models answered 2 to 3 points fewer questions right with the skill. On the questions about what to do, the gap was 4 to 8 points.

But 9 of the 83 answer keys were not supported by the notes of the cases. With new keys, the gap on what to do in the full text was at most 2.4 points. A gap is still open for a reader who reads only the first 100 words ([issue 16](https://github.com/ironblock/skills/issues/16)).

In the tests of 2026-12-06, the Opus judge was used. There, readers gave more wrong answers with the skill: 11 of 498, against 1 of 498 without it. On 2026-12-04, with the Fable judge, the counts were 2 to 5 of 166 for the drafts, against 2 of 166.

In the tests of 2026-12-06, the Opus judge also found that 7 of 42 summaries with the skill were more sure of the cause than their notes. Without the skill, it found 0 of 42. The Fable judge read 4 of these 7 summaries, and found none of them more sure. 5 of the 7 are of one case.

No test has measured readers of English as a second language. These tests are too small to show whether these gaps are real. `results/writing-plain-english.md` records each test and its limits.

To use it, copy the folder `skills/writing-plain-english` into the skills folder of your harness. Copy only that folder: the tests and the documentation stay here.

Nothing here comes from any organization's private work.
