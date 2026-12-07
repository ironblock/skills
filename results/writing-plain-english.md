# Test results: writing-plain-english

This file records the tests of the skill and of its check. The file holds no text from any test case. The cases came from the author's own projects or were invented.

- The bench is the set of scripts and texts that ran these tests. The bench is not in this repository. So the texts, the prompts, the reviews and the verdicts of the judges are not public, and a reader cannot check the numbers here.
- Most tests used a small number of texts. A result here says what happened in that test, and does not measure the skill in general.
- The drafts of the skill have numbers in the order of tuning. "The reader rule" is the rule in the skill for a writer that does not know its readers. The section "The rule for readers" tests it.
- Models: the writer was Claude Opus 5.5. The reader models were Claude Sonnet 5.5. The judges were Claude Fable 5.2, unless a section says otherwise.

## Rewrites of tickets and issues (2026-12-02 to 2026-12-04)

- **Texts:** ten tickets and issues that agents wrote in the author's own projects.
- **Method:** the writer rewrote each text with a draft of the skill. A judge compared each rewrite with its source. A rewrite changed a claim when a reader who did not see the session would act or believe differently. A change in how sure the reader is also counts.
- **Result for the eighth draft:** 1 rewrite of 10 changed a claim. On average, the rewrites were 1.26 times as long as their sources.
- **Result for the draft with the reader rule (2026-12-04):** the same, 1 of 10 and 1.26.
- During the tuning, a second judge compared the rewrites of two drafts, for a reader of English as a second language. Its verdicts are not recorded here.

## Chat summaries for mixed readers (2026-12-04)

- **Cases:** 7 invented cases. Each case is the notes of an agent that found the cause of a failed run of a data pipeline. For each case, the writer wrote one Slack summary for four or five groups of readers. The task named the groups.
- **Method:** for each group, a reader model read the summary and answered two or three questions. A judge scored the answers. A second judge looked for ten kinds of writing fault. "First 100 words" is the score when three of the groups read only the first 100 words.
- **Arms:** "Template" is a short summary in the style of an automated alert, which came with each case. Template has 1 summary for each case. "No skill" is the writer with the task only. Each arm with a writer had 2 tries for each case, so 14 summaries.

| Arm | Answers right | Answers right, first 100 words | Faults in each summary | Words |
|---|---|---|---|---|
| Template | 58% | 43% | 7.0 | 57 |
| No skill | 96% | 59% | 1.3 | 300 |
| Skill, eighth draft | 94% | 54% | 1.7 | 340 |
| Skill, with the reader rule | 94% | 60% | 0.9 | 366 |

- Reader models answered about as well without the skill as with it: 96% against 94%.
- The arms had different faults. The eighth draft put an identifier before the main message in 7 of 14 summaries. It stated a guessed cause as a fact in 3 of 14.
- With the reader rule, both faults were in 0 of 14. These counts compare two drafts of the skill, not the skill with no skill.
- The writer with no skill gave no actor for a request in 3 of 14 summaries. Each arm with the skill did that in 0 of 14.
- Each arm with a writer left an abbreviation unexplained in 12 to 14 summaries of 14.
- The two drafts of the skill differ by one rule, and their scores for the first 100 words differ by 6 points. At this size, that score cannot rank two drafts. In the tests of 2026-12-06, the same arm with no skill scored 60% in one batch and 65% in the next.

## The rule for readers (2026-12-04)

- **Method:** agents with tools wrote a summary from the notes of one case. There were three situations: the readers are unknown, the readers are given, and no user can answer. Each form of the rule ran once in each situation.
- **Result:** with no rule, the agent wrote the summary and asked the user nothing. The rule was tested as a list and as a Mermaid graph. In both forms, when the readers were unknown, the agent asked the user which terms the readers know. When the readers were given or no user could answer, the agent wrote the summary, and listed the terms that it treated as known.
- In one run for each situation, the list and the graph gave the same behaviour, so the skill uses the list.

## A fresh reader of a real draft (2026-12-06)

- **Text:** a draft issue for an open-source project, by the author. The draft is not public. A session wrote it with the skill. The check found nothing in it, and the session's own reread found no fault.
- **Method:** Claude Sonnet 5.5 reviewed the draft 6 times. Each review had the draft and one paragraph about the reader and the purpose, and no tools. Three reviews also had `SKILL.md`, and the instruction to do step 4 of its Check section. At that time, step 4 was a reread as a reader who was not there.
- **Scoring:** the Claude Opus 5.5 session that ran the test scored the reviews against a list of faults. It checked each fault against the draft and the raw data. The list started with the faults that this session found first, so the scoring may favour those faults.
- **Result:** each review found real faults that the writer had missed. For example, one sentence said the opposite of the table under it.

| Fault | Reviews with `SKILL.md` | Reviews without it |
|---|---|---|
| A sentence that its table contradicts | 2 of 3 | 2 of 3 |
| No noise level for the measurements | 1 of 3 | 3 of 3 |
| The test does not name its hardware | 0 of 3 | 2 of 3 |
| The worst case is a synthetic input, not a real one | 1 of 3 | 2 of 3 |
| A word with two meanings | 3 of 3 | 3 of 3 |
| Two numbers for one case that do not agree | 3 of 3 | 2 of 3 |
| All six | 10 of 18 | 14 of 18 |

- Each review with the skill also asked the writer to define a symbol that is standard in the reader's field.
- **Scope:** this result is about a reviewer, not a writer. With only 3 reviews in each arm, the test cannot show that `SKILL.md` makes a reviewer worse. The test shows nothing about the effect of the skill on a writer.
- **A narrow review:** 3 more reviews had no skill and a narrower request. The reviewer listed only where a reader could misread the draft, could not tell what to do, or would find a contradiction. It suggested no new content.
- Each of the 3 narrow reviews found the contradicted sentence, the word with two meanings and the two numbers that do not agree. None found the missing noise level or the synthetic input.
- All 3 narrow reviews also found a new fault, which none of the first 6 reviews found. The measure in the draft could not support one of its claims.
- The narrow reviews gave no advice about words, and were about half as long as the other reviews.

## The fresh-reader step for writers (2026-12-06)

Step 4 of the Check section of `SKILL.md` now asks the writer to give a text of more than about 100 words to a subagent. The subagent gets the text, and not the writer's notes.

- **Compliance:** 4 writers with tools wrote a Slack summary of an invented case. All 4 started the subagent. None put the notes or the skill in its prompt. All 4 checked each item against their notes, and named the items that they did not take.
- One writer gave the subagent a path to the folder of the notes, and told it not to read the notes. The skill now says to put the text in the prompt, and to give no path.
- **Edge cases, 2 writers each:** for a reply of about 30 words, both writers read it again and started no subagent. With no tool for a subagent, both writers said in their reply that no fresh reader read the text. For a Jira ticket, both ran the check with `--format jira`, kept the wiki markup, and put the text in the prompt of the subagent.

### Effect on the writer

- **Cases and method:** the 7 invented cases of 2026-12-04, with 3 tries for each case and arm. The writer had no tools, so the bench did the review. A second call to the writer model got only the summary, the groups of readers and the purpose. The writer then revised its summary with its notes and the review.
- The skill also asks the writer to give the reviewer the terms that each group knows. This test did not give them.
- **Batches:** the arms ran in two batches. Each batch has its own runs of "No skill" and "Skill".
- **Judge:** the Fable judge was not available for the second batch. So Claude Opus 5.5 judged both batches again, and the table uses the Opus judge. In batch 1, the two judges agreed on the direction of each difference between arms.
- **Arms:** "Plain review" asks the reviewer what it would change. "Narrow review" asks only where a reader could misread the text, could not tell what to do, or would find a contradiction. It asks for no new content.
- "Strict writer" tells the writer to add no claim, request, explanation or statement of what is not known, unless its notes give it. The narrow review always had the strict writer.

| Arm | Batch | Answers right | Answers right on what to do | What to do, first 100 words | Faults in each summary | Unsupported claims in each summary | Words |
|---|---|---|---|---|---|---|---|
| No skill | 1 | 95% | 92% | 66% | 2.0 | 2.3 | 314 |
| No skill, plain review | 1 | 90% | 77% | 50% | 1.8 | 3.0 | 390 |
| Skill | 1 | 92% | 86% | 57% | 1.3 | 1.4 | 363 |
| Skill, plain review | 1 | 92% | 79% | 56% | 1.4 | 1.9 | 462 |
| No skill | 2 | 95% | 89% | 77% | 2.0 | 2.2 | 313 |
| Skill | 2 | 92% | 84% | 70% | 1.5 | 1.4 | 372 |
| Skill, narrow review | 2 | 92% | 86% | 60% | 1.3 | 0.6 | 392 |
| Skill, plain review, strict writer | 2 | 93% | 87% | 67% | 1.4 | 1.2 | 385 |

- **Plain review, batch 1:** here the writer was not told to stay within its notes. After the plain review, answers on what to do fell by 15 points without the skill, and by 7 points with it. The summaries got 24 to 27% longer, and had more unsupported claims.
- The likely reason: the reviewer asked for what the readers might want, and the writer filled the gaps from outside its notes. A sample of the added claims holds requests, explanations and statements of what is not known.
- **Plain review with the strict writer, batch 2:** no score fell, and the unsupported claims went from 1.4 to 1.2.
- **Narrow review, batch 2:** the scores on the full text did not fall. The unsupported claims went from 1.4 to 0.6. The narrow review always had the strict writer. So this test cannot separate the effect of the review from the effect of the instruction to the writer.
- With the narrow review, the score for what to do in the first 100 words fell from 70% to 60%. That score is noisy: "No skill" got 66% in batch 1 and 77% in batch 2.
- The skill now asks for the narrow review. It also tells the writer to add nothing that its notes or sources do not give.
- **Scope:** these are invented cases, read by reader models. Before any review, reader models answered 92 to 95% of the questions right, so a review had little room to raise the scores. The real draft above had faults that a reader would act on. This bench cannot show the value of a review for such a draft.
- In both batches, "No skill" had 3 points more answers right than "Skill", and 5 to 6 points more on what to do. The summaries with the skill were longer, and had fewer faults and fewer unsupported claims.

## Bugs found in the check

- **2026-12-06:** under `python3 -I`, the check stopped with "No module named 'plainlint'" and exit status 1. Status 1 means "a finding to fix". Fixed: the check adds its own folder to the import path, and an error gives status 2.

### A search for edge cases (2026-12-06)

- **Method:** six agents each tried one area of the check with realistic inputs. The areas were the Slack format, the Jira format, Markdown parsing, the rules, the comparison of a rewrite with its source, and the command line.
- **Verification:** for each reported bug, one more agent tried to reproduce it. Another agent tried to show that the behaviour was intended. A bug counted only when both reproduced it and the second agent called it a defect. A last agent looked for areas that nobody had tried.
- **Result:** of 105 reported bugs, 87 were confirmed. The last agent found 15 more, so there were 102 in all.
- **Examples of serious bugs:** the check read part of a text as code, and gave no warning. This happened after a Slack code fence on a line with other text, and after a Jira code block inside a quote. Also, a URL at the end of a sentence took the full stop, so the check read two sentences as one.
- **Fixes:** one agent for each area fixed the bugs of that area, and added tests. Of the 102 bugs, the agents fixed 95, fixed 4 in part, and left 3. The tests went from 30 to 134.
- Later fixes closed 1 of the 3 bugs that were left, and 2 of the 4 parts. `docs/writing-plain-english.md` lists the 4 that are left, under "Known bugs".
- **Comparison on the bench:** the old and the new check ran on 905 texts. Of these, 901 came from the bench, and 4 are the Markdown files of this repository. Judges compared samples of each kind of change.
- Of 106 samples, the new check was better on 92, worse on 7, and the same on 7. For each kind of change, a second judge tried to show a wrong verdict, and found none.
- The 7 worse samples had 4 causes. 3 of the causes are now fixed, with a test for each.
- The 4th cause is left. An aside in brackets can now go over two lines, as it should. But in a text with no full stops, the check reads several lines as one sentence. So the check can count two asides on different lines as two asides in one sentence.
- After the fixes, the comparison ran again on the same 905 texts, with no error. Nobody judged its samples again. The tests are now 142.
