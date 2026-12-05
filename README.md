# skills

Agent skills, each in its own folder with a `SKILL.md` that agent harnesses can load.

## writing-plain-english

The skill is for writing or rewriting text that a person will read without your session. Such text can be a ticket, a pull request description, a review comment, a chat message, a summary, a usage guide or a report. Its readers include people who read English as a second language, and mixed groups such as specialists and managers. A rewrite does not change the claims of its source.

- `SKILL.md` is the skill.
- `check.py` is the check it runs. The check needs Python 3 and the package `markdown-it-py`, which `uv` gets by itself.
- `README.md` in the folder describes the check and what it does not cover.

The skill was tuned on agent-written tickets and issues. A model rewrote each text with a draft of the skill. One judge compared each rewrite with its source. A second judge compared the rewrites of two drafts, for a reader of English as a second language.

The first judge used this rule: a rewrite changes a text materially when a reader without the session would act or believe differently. A change in how sure the reader is also counts.

A later test used invented chat summaries for mixed groups of readers. With the skill, the summaries had fewer writing faults. Reader models answered questions about them equally well with the skill and without it.

To use it, copy the folder into your harness's skills directory.

Nothing here comes from any organization's private work.
