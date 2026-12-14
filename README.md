# skills

Claude plugins, each in its own folder under `plugins/`. A plugin holds one or more agent skills. Each skill is a folder with a `SKILL.md` that agent harnesses can load. The plugins do not depend on each other, so you can install only the ones that you want.

## Install

This repository is a marketplace of Claude plugins, with the name `ironblock`. The marketplace has these plugins:

- `plain-english`: write or rewrite text for a reader who was not in your session.

In Claude Code, in a terminal or in the Code tab of the Claude app, run this command:

```text
/plugin install plain-english --marketplace ironblock/skills
```

From a shell, run these commands:

```bash
claude plugin marketplace add ironblock/skills
claude plugin install plain-english@ironblock
```

In the Claude app or on claude.ai, open Customize, and then Plugins. Choose Add, then Add marketplace, and enter `ironblock/skills`. Then install the plugins that you want from that marketplace.

A plugin gets only its own folder under `plugins/`. The tests and the documentation stay here. A skill in a plugin has the name `<plugin>:<skill>`, such as `plain-english:plain-english`.

To get a new version in Claude Code, run these commands, and then start Claude Code again:

```bash
claude plugin marketplace update ironblock
claude plugin update plain-english@ironblock
```

For other harnesses, copy the folder of a skill into the skills folder of the harness. For example, copy `plugins/plain-english/skills/plain-english`. Copy only that folder.

The skill `plain-english` had the name `writing-plain-english` before. If you copied the folder `skills/writing-plain-english` before, delete that copy. Otherwise the harness loads the skill twice.

Users get a change to a plugin only when its version goes up. A pull request does not have to change the version. To release a plugin, follow these steps:

1. Raise the `version` in the `.claude-plugin/plugin.json` of the plugin, and merge that change.
2. Run `git pull` on `main`. Then run `claude plugin tag plugins/<plugin> --push`. The command checks the manifests, and pushes a tag such as `plain-english--v0.1.0`.

## plain-english

The skill is for writing or rewriting text that a person will read without your session. Such text can be a ticket, a pull request description, a review comment, a chat message, a summary, a usage guide or a report. Its readers include people who read English as a second language, and mixed groups such as specialists and managers. In a rewrite, the skill asks the writer to keep the claims of the source.

- `plugins/plain-english/` is the plugin. Its skill is in `skills/plain-english/`: `SKILL.md`, its reference file, and `check.py`, the check that it runs. The check needs Python 3.10 or later and the package `markdown-it-py`. With `uv` on the machine, `uv` gets the package.
- `docs/plain-english.md` describes the check and what it does not cover.
- `tests/plain-english/` holds the tests of the check.
- `results/plain-english.md` records the tests of the skill.

The skill was tuned on tickets and issues that agents wrote, and later on invented chat summaries. A model rewrote each ticket with a draft of the skill, and a judge compared each rewrite with its source.

A rewrite changed a claim when a reader who did not see the session would act or believe differently. A change in how sure the reader is also counts. With each of two drafts, 1 of 10 rewrites changed a claim. The drafts were tuned on these same 10 tickets.

On 2026-12-07, writers rewrote those 10 texts and 4 more. They rewrote each text 3 times with no skill, and 3 times with the skill at commit `6f0ccb7`. Two more agents checked each rewrite that the judge marked as changed, and 8 of each arm that it marked as the same. The agents did not know the arm.

With no skill, Claude Opus 5.5 changed a claim in 9 of 42 rewrites. With the skill, it changed a claim in 3 of 42. That gap can come from chance.

In the tests on chat summaries, the later drafts of the skill gave summaries with fewer writing faults and fewer unsupported claims. But the skill was tuned on the same cases, and on the faults that the judge looks for.

Reader models answered 2 to 3 points fewer questions right with the skill. On the questions about what to do, the gap was 4 to 8 points.

But 9 of the 83 answer keys were not supported by the notes of the cases. With new keys, the gap on what to do in the full text was at most 2.4 points. A gap is still open for a reader who reads only the first 100 words ([issue 16](https://github.com/ironblock/skills/issues/16)).

In the tests of 2026-12-06, the Opus judge was used. There, readers gave more wrong answers with the skill: 11 of 498, against 1 of 498 without it. On 2026-12-04, with the Fable judge, the counts were 2 to 5 of 166 for the drafts, against 2 of 166.

The Opus judge also rated how sure each summary of 2026-12-06 was of the cause. It found 7 of 42 summaries with the skill more sure than their notes, and 0 of 42 without the skill. The Fable judge read 4 of these 7, and found none of them more sure. 5 of the 7 are of one case.

A small open model, Inkling 2 Mini, ran both tests on 2026-12-07 ([issue 15](https://github.com/ironblock/skills/issues/15)). In the rewrites, it changed a claim in about 25 of 42 with no skill, and in 7 of 38 with the skill. 4 more of its rewrites with the skill came back empty.

On texts of more than 600 words, the small model sometimes thought until it reached the limit of 48,000 output tokens. This happened mostly in its second call, which corrects the draft after the check. With a limit of 96,000 tokens, none of 12 rewrites of these texts came back empty ([issue 35](https://github.com/ironblock/skills/issues/35)). If you use the skill with a small reasoning model, give it a high limit of output tokens.

In the chat summaries, the skill gave the small model fewer faults. Its readers of the first 100 words also answered more questions on what to do right: 46% against 20%. But with the skill, it was less sure of some causes than its notes were, and it took about 27 times as long.

A change on 2026-12-07 tells the writer to give each claim the certainty that its notes give it ([issue 36](https://github.com/ironblock/skills/issues/36)). Before the change, the small model was less sure of the cause than its notes in 13 of 42 summaries. With the change, it was in 4 of 41. With Opus, 10 of 84 summaries were more or less sure than their notes before the change, and 0 of 126 with it.

Feedback from a real use at work added three rules. A line that says where a message comes from goes first, as one short line, unless the user or the channel wants it elsewhere. A name that someone else gave stays as it is. In a chat message, one line can cover all groups that do not have to act.

A test used an invented chat post with such a line. A reviewer with the skill before this rule asked to move that line in 9 of 12 tries. With the rule, it asked in 0 of 12. In that test, the skill with the rule also had a longer step 4.

No test has measured readers of English as a second language. These tests are too small to show whether these gaps are real. `results/plain-english.md` records each test and its limits.

To use it, see [Install](#install).

Nothing here comes from any organization's private work.
