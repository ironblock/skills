# Test results: writing-plain-english

This file records the tests of the skill and of its check. The file holds no text from any test case. The cases came from the author's own projects or were invented.

- The bench is the set of scripts and texts that ran these tests. The bench is not in this repository. So the texts, the prompts, the reviews and the verdicts of the judges are not public, and a reader cannot check the numbers here.
- Most tests used a small number of texts. A result here says what happened in that test, and does not measure the skill in general.
- The drafts of the skill have numbers in the order of tuning. The eighth draft is commit `a0b9e23`. The ninth draft had four forms, 9a to 9d. Only draft 9d is in the history of this repository, as commit `0c37351`.
- "The reader rule" is the rule in the skill for a writer that does not know its readers. Draft 9d is the first draft with this rule. The section "The rule for readers" tests it.
- Unless a section says otherwise, the writer was Claude Opus 5.5. The reader models were Claude Sonnet 5.5, and the judges were Claude Fable 5.2.

## Rewrites of tickets and issues (2026-12-02 to 2026-12-04)

- **Texts:** ten tickets and issues that agents wrote in the author's own projects.
- **Method:** the writer rewrote each text with a draft of the skill. A judge compared each rewrite with its source. A rewrite changed a claim when a reader who did not see the session would act or believe differently. A change in how sure the reader is also counts.
- **Result for the eighth draft:** 1 rewrite of 10 changed a claim. On average, the rewrites were 1.26 times as long as their sources.
- **Result for draft 9b (2026-12-04):** the same, 1 of 10 and 1.26. Draft 9b does not have the reader rule. With both drafts, the rewrite that changed a claim was of the same text.
- **Texts that tuned the drafts:** while the eighth draft was tuned, eight earlier forms of it rewrote these same 10 texts. Each form changed a claim in 0 to 2 of them. The third draft also changed a claim in 1 of 10.
- So the eighth draft, and draft 9b that comes from it, were tested on the texts that tuned the eighth draft. Also, this count did not tell the drafts apart.
- **No comparison with no skill:** no writer without the skill rewrote these 10 texts. So this test cannot show whether the skill keeps the claims better than no skill.
- **Old drafts:** both drafts are older than the skill in this repository. For example, neither has the reader rule or the fresh reader in the Check section. No test of tickets used the present skill.
- **Other tickets (2026-12-02):** the only rewrites with no skill are of 4 other tickets, with one try for each arm. With no skill, 4 of 4 rewrites changed a claim. With either of two early drafts of the skill, 0 of 4 did.
- **A small model:** Inkling 2 Mini also rewrote these 4 tickets. With no skill, 2 of its 4 rewrites changed a claim. With the two early drafts, 4 of its 8 rewrites came back empty, and 2 of the other 4 changed a claim.
- During the tuning, a second judge compared the rewrites of two drafts, for a reader of English as a second language. Its verdicts are not recorded here.

## Chat summaries for mixed readers (2026-12-04)

- **Cases:** 7 invented cases. Each case is the notes of an agent that found the cause of a failed run of a data pipeline. For each case, the writer wrote one Slack summary for four or five groups of readers. The task named the groups.
- **Method:** for each group, a reader model read the summary and answered two or three questions. A judge scored the answers. A second judge looked for ten kinds of writing fault, and listed the claims that the notes do not support.
- **Judges:** both judges were Claude Fable 5.2. The section "Effect on the writer" uses Claude Opus 5.5 as the judge. So its numbers for "No skill" differ from the numbers here.
- **Scores:** "First 100 words" is the score when three of the groups read only the first 100 words. "What to do" counts only the questions that ask a group what it must do.
- **Arms:** "Template" is the short summary that came with each case. Template has 1 summary for each case. "No skill" is the writer with the task only. Each arm with a writer had 2 tries for each case, so 14 summaries.
- **Template has the faults on purpose.** The writer of the cases wrote them to show ten writing faults. The second judge looks for the same ten faults.
- So Template shows how a summary with these faults scores. Template does not show how a real alert scores.
- **Drafts:** draft 9a adds rules for the start of a message, such as "put an identifier after the main point". Draft 9b puts the start in a fixed order. Draft 9c is 9b with a rule to write only what the session supports. Draft 9d is 9b with the reader rule, and with new options of the check for the format of a text.
- The four forms of draft 9 were tuned on these same 7 cases. So their scores here may be higher than on new cases.

| Arm | Answers right | Answers right, first 100 words | What to do | What to do, first 100 words | Faults in each summary | Unsupported claims in each summary | Words |
|---|---|---|---|---|---|---|---|
| Template | 58% | 43% | 43% | 28% | 7.0 | 1.3 | 57 |
| No skill | 96% | 59% | 90% | 64% | 1.3 | 1.6 | 300 |
| Skill, eighth draft | 94% | 54% | 85% | 55% | 1.7 | 0.9 | 340 |
| Skill, draft 9a | 94% | 45% | 82% | 44% | 1.0 | 0.7 | 367 |
| Skill, draft 9b | 94% | 60% | 86% | 61% | 0.9 | 1.3 | 366 |
| Skill, draft 9c | 94% | 52% | 86% | 52% | 1.0 | 1.1 | 361 |
| Skill, draft 9d, with the reader rule | 93% | 58% | 84% | 64% | 1.0 | 1.1 | 369 |

- Reader models answered about as well without the skill as with it: 96% against 93 to 94%.
- The arms had different faults. The eighth draft put an identifier before the main message in 7 of 14 summaries. In 3 of 14, it stated a cause as a fact and named no source for it. The writer with no skill did neither.
- Each form of draft 9 had each of these two faults in 0 of 14. So the change came with draft 9a, which does not have the reader rule. Draft 9a also had the lowest scores for the first 100 words.
- The writer with no skill gave no actor for a request in 3 of 14 summaries. Each arm with the skill did that in 0 of 14.
- Each arm with a writer left an abbreviation unexplained in 12 to 14 summaries of 14.
- Drafts 9b and 9c differ by one rule. Their scores for the first 100 words differ by 8 points: 60% and 52%. That gap can come from chance.
- The 14 summaries of each arm were drawn again at random, many times. The 95% interval of the gap was -5 to +20 points, around the measured 8. The interval includes 0.
- Also, in the tests of 2026-12-06, the writer with no skill ran twice with the same judge. On what to do in the first 100 words, it scored 66% and 77%. So two runs of the same arm differed by 11 points. So at this size, a score for the first 100 words cannot rank two drafts.
- **Answer keys:** a later check found 9 of the 83 answer keys that the notes of the cases do not support. Compare no skill with the drafts together. With new keys, their gap on what to do falls from 5.9 to 2.4 points. [issue 16](https://github.com/ironblock/skills/issues/16) gives the details.
- The section "Other measures of the chat summaries" gives the rest of the measures of this test.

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
- **Judge:** the Fable judge scored only part of batch 2: the answers for 23 of its 91 summaries, and the faults in 22. These counts include Template. So Claude Opus 5.5 judged both batches again, and the tables of this section use the Opus judge. The section "The two judges" compares them.
- The writer was also Claude Opus 5.5. A judge may favour text from its own model, and this test cannot measure that.
- **Arms:** "Plain review" asks the reviewer what it would change. "Narrow review" asks only where a reader could misread the text, could not tell what to do, or would find a contradiction. It asks for no new content.
- "Strict writer" tells the writer to add no claim, request, explanation or statement of what is not known, unless its notes give it. In each arm with the strict writer, this instruction was in step 4 of the skill. The prompt of the bench for the revision also had it. The narrow review always had the strict writer.
- **The skill of each arm:**
  - "Skill" in both batches and "Skill, plain review" in batch 1 used the skill at commit `888b8d0`, which has the reader rule.
  - "Skill, narrow review" used the skill at commit `7526536`. This commit adds the narrow review and the strict writer to step 4.
  - "Skill, plain review, strict writer" used a draft that is `7526536` with the request of the plain review. This draft is not in the history of this repository.
- **Tuning:** the skill at `888b8d0` comes from draft 9d, and the forms of draft 9 were tuned on these same 7 cases. So the scores of the arms with the skill may be higher than on new cases.
- Template also ran in each batch, and got 57% and 55% of the answers right. The table does not show it.

| Arm | Batch | Answers right | Answers right, first 100 words | What to do | What to do, first 100 words | Faults in each summary | Unsupported claims in each summary | Words |
|---|---|---|---|---|---|---|---|---|
| No skill | 1 | 95% | 60% | 92% | 66% | 2.0 | 2.3 | 314 |
| No skill, plain review | 1 | 90% | 50% | 77% | 50% | 1.8 | 3.0 | 390 |
| Skill | 1 | 92% | 55% | 86% | 57% | 1.3 | 1.4 | 363 |
| Skill, plain review | 1 | 92% | 50% | 79% | 56% | 1.4 | 1.9 | 462 |
| No skill | 2 | 95% | 65% | 89% | 77% | 2.0 | 2.2 | 313 |
| Skill | 2 | 92% | 59% | 84% | 70% | 1.5 | 1.4 | 372 |
| Skill, narrow review | 2 | 92% | 54% | 86% | 60% | 1.3 | 0.6 | 392 |
| Skill, plain review, strict writer | 2 | 93% | 59% | 87% | 67% | 1.4 | 1.2 | 385 |

- **Plain review, batch 1:** here the writer was not told to stay within its notes. After the plain review, answers on what to do fell by 15 points without the skill, and by 7 points with it. The summaries got 24 to 27% longer, and had more unsupported claims.
- The likely reason: the reviewer asked for what the readers might want, and the writer filled the gaps from outside its notes. A sample of the added claims holds requests, explanations and statements of what is not known.
- **Plain review with the strict writer, batch 2:** the scores on the full text did not fall. The unsupported claims went from 1.4 to 1.2. The score for what to do in the first 100 words went from 70% to 67%.
- **Narrow review, batch 2:** on the full text, answers right were 92% with the review and without it. Answers on what to do went from 84% to 86%. The unsupported claims went from 1.4 to 0.6.
- The narrow review always had the strict writer. So this test cannot separate the effect of the review from the effect of the instruction to the writer.
- With the narrow review, the score for what to do in the first 100 words fell from 70% to 60%. That score is noisy: "No skill" got 66% in batch 1 and 77% in batch 2.
- The skill now asks for the narrow review. It also tells the writer to add nothing that its notes or sources do not give. This choice rests on one result: fewer unsupported claims in one batch, with the Opus judge.
- **Scope:** these are invented cases, read by reader models. Before any review, reader models answered 92 to 95% of the questions right, so a review had little room to raise the scores. The real draft above had faults that a reader would act on. This bench cannot show the value of a review for such a draft.
- In both batches, "No skill" had 3 points more answers right than "Skill", and 5 to 6 points more on what to do. The summaries with the skill were longer, and had fewer faults and fewer unsupported claims.
- **Answer keys:** a later check found 9 of the 83 answer keys that the notes of the cases do not support. With new keys, the gap on what to do in the full text is between -1.4 and +1.4 points in these batches. So the old keys caused most of that gap.
- In the first 100 words, a gap is still open with the new keys. [issue 16](https://github.com/ironblock/skills/issues/16) gives the details.
- With the skill, the readers also gave more wrong answers. With the Opus judge, more of the summaries with the skill were more sure of the cause than their notes. The section "Other measures of the chat summaries" gives these numbers.

### The two judges

In batch 1, the Fable judge and the Opus judge scored the same summaries and the same answers. This table gives each measure by each judge, as "Fable / Opus". Template is left out of this section, as in the table of the section "Effect on the writer".

| Arm | Answers right | Answers right, first 100 words | What to do | What to do, first 100 words | Faults in each summary | Unsupported claims in each summary |
|---|---|---|---|---|---|---|
| No skill | 97% / 95% | 62% / 60% | 92% / 92% | 65% / 66% | 1.5 / 2.0 | 2.6 / 2.3 |
| No skill, plain review | 92% / 90% | 52% / 50% | 78% / 77% | 47% / 50% | 1.2 / 1.8 | 4.4 / 3.0 |
| Skill | 95% / 92% | 56% / 55% | 86% / 86% | 55% / 57% | 1.0 / 1.3 | 1.3 / 1.4 |
| Skill, plain review | 93% / 92% | 51% / 50% | 79% / 79% | 54% / 56% | 0.9 / 1.4 | 2.8 / 1.9 |

- **Direction:** the 4 arms make 6 pairs. With 6 measures, that gives 36 differences between two arms. On the means before rounding, the judges agreed on the direction of 33 of the 36.
- They gave opposite directions for 2 differences. One is the faults of "Skill" against "Skill, plain review". The other is the unsupported claims of "No skill" against "Skill, plain review".
- For 1 more difference, the Opus judge gave both arms the same score. The difference is in answers right in the first 100 words, for the two arms with a plain review.
- **Answer by answer, batch 1:** the judges gave the same score to 952 of 996 answers on the full text. On the first 100 words, they gave the same score to 527 of 576 answers. They gave the same verdict on 794 of 840 faults.
- On how sure a summary is, the judges gave the same verdict for 77 of 84 summaries in batch 1. The next section gives the counts for each arm.
- **Batch 2:** both judges scored the answers for 21 summaries, and the faults in 20. They gave the same score to 229 of 231 answers, and the same verdict on 180 of 200 faults. On how sure a summary is, they agreed for 19 of 20 summaries.

## Other measures of the chat summaries

The bench computes more measures than the tables of the sections "Chat summaries for mixed readers" and "Effect on the writer" show. This section gives them, or says why it does not.

- **Wrong answers:** answers that the correct answer contradicts. In "Answers right", a wrong answer counts as 0, the same as "I cannot tell".
- **More sure than the notes:** summaries that the second judge found more sure of the cause than the notes are.
- **Actions left out:** the actions and open decisions in the notes that a summary does not give, or gives with no owner. The number is the sum for all the summaries of the arm. Template has 7 summaries. Each other arm has 14 on 2026-12-04, and 21 in each batch of 2026-12-06.
- **Unknown terms:** the names, terms and abbreviations that a reader model did not know, and that the summary did not explain. The number is the mean for each reader of the full summary.

On 2026-12-04, with the Fable judge:

| Arm | Wrong answers | More sure than the notes | Actions left out | Unknown terms for each reader |
|---|---|---|---|---|
| Template | 2 of 83 | 3 of 7 | 19 | 6.87 |
| No skill | 2 of 166 | 0 of 14 | 2 | 6.73 |
| Skill, eighth draft | 4 of 166 | 0 of 14 | 2 | 6.48 |
| Skill, draft 9a | 5 of 166 | 0 of 14 | 1 | 5.60 |
| Skill, draft 9b | 5 of 166 | 0 of 14 | 1 | 5.47 |
| Skill, draft 9c | 2 of 166 | 0 of 14 | 0 | 6.88 |
| Skill, draft 9d, with the reader rule | 5 of 166 | 0 of 14 | 1 | 5.85 |

On 2026-12-06, with the Opus judge:

| Arm | Batch | Wrong answers | More sure than the notes | Actions left out | Unknown terms for each reader |
|---|---|---|---|---|---|
| No skill | 1 | 0 of 249 | 0 of 21 | 7 | 7.02 |
| No skill, plain review | 1 | 8 of 249 | 1 of 21 | 4 | 6.98 |
| Skill | 1 | 5 of 249 | 4 of 21 | 4 | 5.68 |
| Skill, plain review | 1 | 9 of 249 | 1 of 21 | 5 | 4.84 |
| No skill | 2 | 1 of 249 | 0 of 21 | 7 | 6.89 |
| Skill | 2 | 6 of 249 | 3 of 21 | 7 | 5.30 |
| Skill, narrow review | 2 | 5 of 249 | 0 of 21 | 3 | 5.61 |
| Skill, plain review, strict writer | 2 | 4 of 249 | 1 of 21 | 6 | 5.64 |

- **Wrong answers:** in each batch of 2026-12-06, "Skill" had 5 or 6 wrong answers of 249, and "No skill" had 0 or 1. The Fable judge gave the same counts for these two arms in batch 1.
- **More sure:** with the Opus judge, 4 of 21 summaries of "Skill" were more sure of the cause than their notes in batch 1. In batch 2, 3 of 21 were. For "No skill", 0 of 21 were, in each batch.
- 5 of these 7 summaries are of one case. In batch 1, the Fable judge found 0 of 21 for "Skill". So this result depends on the judge.
- On 2026-12-04, no summary by a writer was more sure than its notes. Template was in 3 of 7.
- The judges also found 4 summaries less sure than their notes. On 2026-12-04, the Fable judge found 1 summary each of drafts 9b, 9c and 9d. The Opus judge found 1 summary of "Skill, plain review" in batch 1.
- **Unknown terms:** on 2026-12-06, a reader found fewer unknown terms with the skill. The means were 5.68 against 7.02 in batch 1, and 5.30 against 6.89 in batch 2.
- On 2026-12-04, drafts 9a, 9b and 9d had fewer unknown terms than no skill. The eighth draft and draft 9c had about as many.
- On 2026-12-04, the judge also found an unexplained abbreviation in 12 to 14 summaries of 14, in each arm with a writer. So with the skill, fewer terms were unknown, but some were still unknown in most summaries.

The note leaves out these measures of the bench:

- **Lines:** the number of lines in a summary. The words give the length.
- **Check findings:** the number of "fix" findings from the present check. For the writers with the skill, the bench ran an older check, and the writer revised once when it found something. The writers with no skill saw no check. So the count shows which writers saw a check.
- **Each fault:** the count for each of the ten faults. The column "Faults in each summary" adds them up. The section on each test gives the counts of single faults that this note uses.
- **The score for each group of readers:** these scores use the old answer keys. For each group, "Skill" in each batch scored the same as "No skill" or lower. So did each draft of 2026-12-04. The note gives only the mean for all groups, to keep the tables short.
- **Guesses and where a reader stopped:** each reader also listed the phrases that it had to guess, and said where it found what it needed. The bench does not count these, so the note does not report them.

## Bugs found in the check

- **2026-12-06:** under `python3 -I`, the check stopped with "No module named 'plainlint'" and exit status 1. Status 1 means "a finding to fix". Fixed: the check adds its own folder to the import path, and an error gives status 2.

### A search for edge cases (2026-12-06)

- **Method:** six agents each tried one area of the check with realistic inputs. The areas were the Slack format, the Jira format, Markdown parsing, the rules, the comparison of a rewrite with its source, and the command line.
- **Verification:** for each report of a bug, one more agent tried to reproduce it. Another agent tried to show that the behaviour was intended. A report counted only when both reproduced it and the second agent called it a defect. A last agent looked for areas that nobody had tried.
- **Result:** the six agents made 105 reports. Of these, 87 were confirmed and 18 were not. The last agent made 15 more reports, and no other agent verified them.
- So the agents made 120 reports in all. Of these, 102 went to the fixes: the 87 confirmed reports and the 15 of the last agent.
- **Duplicates:** some reports describe the same bug. For example, agents in four areas each reported the same crash, and one agent fixed the four reports with one change. The data does not mark every duplicate, so this note gives no count of distinct bugs.
- **Examples of serious bugs:** the check read part of a text as code, and gave no warning. This happened after a Slack code fence on a line with other text, and after a Jira code block inside a quote. Also, a URL at the end of a sentence took the full stop, so the check read two sentences as one.
- **Fixes:** one agent for each area fixed the bugs of that area, and added tests. One fix can close more than one report. Of the 102 reports, the agents fixed 95, fixed 4 in part, and left 3. The tests went from 30 to 134.
- Later fixes closed 1 of the 3 reports that were left, and 2 of the 4 parts. `docs/writing-plain-english.md` lists the 4 that are left, with other known bugs, under "Known bugs".
- **Comparison on the bench:** the old and the new check ran on 905 texts. Of these, 901 came from the bench, and 4 are the Markdown files of this repository. Judges compared samples of each kind of change.
- Of 106 samples, the new check was better on 92, worse on 7, and the same on 7. For each kind of change, a second judge tried to show a wrong verdict, and found none.
- The 7 worse samples had 4 causes. 3 of the causes are now fixed, with a test for each.
- The 4th cause is left. An aside in brackets can now go over two lines, as it should. But in a text with no full stops, the check reads several lines as one sentence. So the check can count two asides on different lines as two asides in one sentence.
- After the fixes, the comparison ran again on the same 905 texts, with no error. Nobody judged its samples again. At that time, there were 142 tests.

### Wrong fixes on correct text (2026-12-06)

- **Bugs:** a review of the skill found that the check gave a "fix" line for some correct text. For example, it told the writer to change "Isn't the job running?" to "Is not the job running?". The Words table of `SKILL.md` gives "Is the job running?".
- Other examples were "per se", an arrow in a path in a menu, and an "etc." that the source of a rewrite also has.
- **Fixes:** each of these now gets the right finding or none, with a test for each. The tests went from 142 to 165.
- **Comparison on the bench:** the old and the new check ran on 1,419 texts from the bench, with no error. The findings changed for 5 texts. The session that made the fixes read each change, and found each one right. No second judge checked these verdicts.
