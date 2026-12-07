# skills

Agent skills, each in its own folder with a `SKILL.md` that agent harnesses can load.

## writing-plain-english

The skill is for writing or rewriting text that a person will read without your session. Such text can be a ticket, a pull request description, a review comment, a chat message, a summary, a usage guide or a report. Its readers include people who read English as a second language, and mixed groups such as specialists and managers. In a rewrite, the skill asks the writer to keep the claims of the source.

- `SKILL.md` is the skill.
- `check.py` is the check it runs. The check needs Python 3.10 or later and the package `markdown-it-py`. With `uv` on the machine, `uv` gets the package.
- `README.md` in the folder describes the check and what it does not cover.

The skill was tuned on tickets and issues that agents wrote, and later on invented chat summaries. A model rewrote each ticket with a draft of the skill, and a judge compared each rewrite with its source.

A rewrite changed a claim when a reader who did not see the session would act or believe differently. A change in how sure the reader is also counts. In 10 rewrites, 1 changed a claim.

In the tests on chat summaries, the later drafts of the skill gave summaries with fewer writing faults and fewer unsupported claims. Reader models answered 2 to 3 points fewer questions right with the skill. These tests are too small to show whether that gap is real. `results/writing-plain-english.md` records each test and its limits.

To use it, copy the folder into your harness's skills directory.

Nothing here comes from any organization's private work.
