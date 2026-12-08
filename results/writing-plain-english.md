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
- **No comparison with no skill:** in this test, no writer without the skill rewrote these 10 texts. So this test cannot show whether the skill keeps the claims better than no skill. The section "A small open model" has that comparison, on these 10 texts and the 4 tickets below.
- **Old drafts:** both drafts are older than the skill in this repository. For example, neither has the reader rule or the fresh reader in the Check section. Until 2026-12-07, no test of tickets used the present skill.
- **Other tickets (2026-12-02):** the only rewrites with no skill are of 4 other tickets, with one try for each arm. With no skill, 4 of 4 rewrites changed a claim. With either of two early drafts of the skill, 0 of 4 did.
- **A small model:** Inkling 2 Mini also rewrote these 4 tickets. With no skill, 2 of its 4 rewrites changed a claim. With the two early drafts, 4 of its 8 rewrites came back empty, and 2 of the other 4 changed a claim.
- The section "A small open model" tests the skill at commit `6f0ccb7` with this model. Its `SKILL.md` differs from the present one in one example.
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

## A small open model (2026-12-07)

This section answers [issue 15](https://github.com/ironblock/skills/issues/15): does the skill work for a small open model?

- **Writers:** Inkling 2 Mini, a small open model, and Claude Opus 5.5. Inkling ran on two servers with different hardware and different serving software. Each call to Inkling asked for "high" reasoning effort, and allowed at most 48,000 output tokens. The thinking counts in these tokens.
- **The skill:** the chat summaries used the skill at commit `bfc8d23`, and the ticket rewrites used commit `6f0ccb7`. `SKILL.md` is the same in both commits. Only the check differs.
- **Judges:** Claude Opus 5.5 judged both tests. The reader model was Claude Sonnet 5.5. Opus also wrote 42 of the summaries and 84 of the rewrites, and a judge may favour text from its own model.
- **A term of the cases in the skill:** in both commits, one example in `SKILL.md` explained a term that the chat-summary cases also use. So a writer with the skill got the meaning of that one term from the skill. Commit `f939bee` replaced the example.
- **Tests:** the tests used only reader models. No test measured readers of English as a second language.

### Chat summaries

- **Cases and method:** the 7 invented cases and the method of "Effect on the writer".
- Each arm with the skill got the check, the narrow review and the strict writer. These arms made 3 to 5 calls for each summary, and the arms with no skill made 1 call. So this test cannot separate the effect of the skill from the effect of the extra passes.
- **Tries:** Inkling had 6 tries for each case and arm on one server. Opus had 3 tries for each case and arm. The second server stopped after 16 summaries of 3 cases, so the table leaves out its summaries.
- **Scores:** the scores use the new answer keys of issue 16. "First 100 words" uses the fair cut of issue 16. That cut tries not to end on a heading or a label, and it tells the reader that the message goes on. In 1 of 149 summaries, the cut ended on a heading.

| Arm | Summaries | Answers right | What to do | What to do, first 100 words | Faults in each summary | Unsupported claims in each summary | Words | Thinking tokens for each summary |
|---|---|---|---|---|---|---|---|---|
| Template | 7 | 56% | 38% | 19% | 8.0 | 1.7 | 57 | - |
| Opus, no skill | 21 | 94% | 90% | 71% | 2.0 | 2.5 | 309 | 711 |
| Opus, skill | 21 | 94% | 92% | 78% | 1.4 | 1.0 | 384 | 7,420 |
| Inkling, no skill | 42 | 90% | 84% | 20% | 4.5 | 1.3 | 201 | 2,100 |
| Inkling, skill | 42 | 90% | 90% | 46% | 2.4 | 1.6 | 321 | 71,380 |

- **No failures:** none of the 293 calls to Inkling failed or came back empty, and each call stopped by itself. 207 of the calls ran for more than 60 seconds.
- In the pilot of 2026-12-02, 4 of 8 tries with older drafts came back empty. That pilot went through a proxy that ended each request after 60 seconds. This test used a direct connection. The result agrees with the proxy as the cause, but it does not prove it.
- **Where Inkling put the requests:** with no skill, Inkling wrote a report. It gave a title with identifiers, then the status and the cause, and the requests at the end. Its first request, or its first line that said that no one had to act, started at about word 141, as a median.
- Such a line started in the first 100 words in 8 of 42 summaries. A request that names an actor did so in 4 of 42.
- The readers of the first 100 words did not misread. The request was not in the part that they read.
- Opus with no skill put the main point in the first line in 13 of 21 summaries. That line held a request with its actor, or a statement that no one has to act.
- **With the skill**, Inkling put the main request in the first 100 words in 25 of 42 summaries. With no skill, it did that in 3 of 42.
- With the skill, Inkling seldom put the lines for the other groups in the first 100 words. The readers of those groups mostly inferred from the main request that the request was not for them.
- On what to do in the first 100 words, Inkling went from 20% to 46%. The gain came from 5 of the 7 cases. In 1 case the score fell, and in 1 case every writer scored 0. With 7 cases, a test over the cases cannot show that the gain is more than chance (sign test, p = 0.22).
- On what to do in the full text, the gain of Inkling comes from the 4 questions whose keys changed in issue 16. On the other questions, the skill made no difference.
- **Faults:** with the skill, Inkling had 2.1 fewer faults in each summary, and fewer in each of the 7 cases (p = 0.016, the lowest p that 7 cases can give). But the skill was tuned to avoid these faults, such as a request with no actor. An abbreviation with no explanation stayed in each of the 84 summaries of Inkling.
- **Unsupported claims:** the skill did not clearly change the count for Inkling. For Opus, the count fell in 6 of 7 cases (sign test, p = 0.13, with no correction for the number of tests).
- A second reading checked all 123 unsupported claims in the summaries of Inkling on the first server. The notes support about 3 in 10 of them.
- The judge also missed some unsupported claims, in both arms of Inkling. So the true counts are not known.
- **New faults with the skill:**
  - The judge found 10 of 42 summaries of Inkling with the skill less sure of the cause than their notes. None of the 100 summaries of the other writer arms was. The skill's own examples, such as "The cause is a guess", may cause this. 6 of the 10 hedges were already in the first draft.
  - After the review, Inkling often added statements that its notes do not give, mostly "it is not known whether…". The prompt for the revision told it not to.
  - By a narrow count, these statements rose in 18 of 42 tries from the first draft to the draft after the review. They fell in 3. That span also holds the revision after the check, so this count cannot separate the review from the check.
  - Opus declined such items of the review. Its count stayed the same in 20 of 21 tries.
  - 7 of the 10 explanations of names that the judge found unsupported were of the term from the example in `SKILL.md`.
  - A later change cut the first of these faults. See "Causes that were less sure than the notes".
- **Cost:** with the skill, Inkling used about 34 times as many thinking tokens for each summary. It took about 27 times as long: about 10 minutes against 21 seconds. The review call thought the most. One review used 47,004 of the 48,000 tokens.
- **The two servers:** the second server wrote 16 summaries. On these, the two servers thought about as much and wrote about as many words.
- On what to do in the first 100 words, the two servers differed by 10 to 17 points, in opposite directions in the two arms. 16 summaries of 3 cases can show only a large gap.
- **A fault of the bench:** in 5 of 51 summaries of Inkling with no skill, the writer closed its text with a wrong marker. So the bench kept the writer's note, 59 to 94 words, at the end of the summary. The note did not reach the first 100 words, but the opening marker stayed as the first line of the summary.

### Ticket rewrites

- **Texts:** the 10 texts of the section "Rewrites of tickets and issues", and the 4 tickets of the pilot of 2026-12-02. Each writer rewrote each text 3 times with the skill and 3 times with no skill.
- The 10 texts tuned the eighth draft, which led to the present skill. So the arms with the skill may do better on these texts than on new texts.
- **Method:** as in "Rewrites of tickets and issues". When the check found something, the writer with the skill saw its output once, and revised. The check found nothing in 6 tries of Opus and 3 tries of Inkling. No fresh reader read the rewrites.
- **Judge:** Opus judged each rewrite.
- **Audit:** two more Opus agents read each rewrite that the judge marked as changed. They also read 8 rewrites of each arm that the judge marked as the same. The agents did not know the writer or the arm.
- One agent checked claim by claim. The other agent asked whether a reader would act or believe differently.
- In the column "Changed a claim, audit", a rewrite counts as changed when both agents found a real change. For the rewrites that the judge marked as the same, the column adds an estimate. The estimate is their number times the share of the sample of 8 that both agents found changed.

| Writer | Arm | Rewrites | Came back empty | Changed a claim, judge | Changed a claim, audit | Length against the source | Thinking tokens for each rewrite |
|---|---|---|---|---|---|---|---|
| Opus | No skill | 42 | 0 | 18 | 9 | 1.56 | 585 |
| Opus | Skill | 42 | 0 | 3 | 3 | 1.25 | 3,587 |
| Inkling | No skill | 42 | 0 | 30 | about 25 | 1.40 | 6,804 |
| Inkling | Skill | 42 | 4 | 13 of 38 | 7 of 38 | 1.07 | 34,448 |

- **Inkling:** with the skill, Inkling changed a claim in 7 of 38 rewrites, against about 25 of 42 with no skill. Over the texts, it changed fewer claims with the skill on 10 of the 14 texts, and more on 2 (p = 0.01).
- **Opus:** with the skill, Opus changed a claim in 3 of 42 rewrites, against 9 of 42 with no skill. Over the texts, it changed fewer claims with the skill on 6 of the 14 texts, and more on 2. This gap can come from chance (p = 0.19).
- **The judge:** for Opus with no skill, the judge found twice as many rewrites with a change as the audit confirmed. Most of the changes that the audit did not confirm were content that the judge called added. Both agents found only 5 of the 17 changes of that kind real.
- The agent that checked claim by claim found more changes than the other agent. It found 13, 3, about 33 and about 14 rewrites with a change, in the order of the table. With each writer, it also found fewer rewrites with a change with the skill.
- **Empty replies:** 4 of the 42 rewrites of Inkling with the skill came back empty. In each of them, the revision after the check thought until it reached the limit of 48,000 tokens. The revision reached the limit on each of the 3 attempts that the bench made for that call.
- The 4 empty rewrites are of 3 texts. Each of the 3 texts has more than 600 words, and only 4 of the 14 texts have that many. With the skill, the thinking of Inkling grows with the length of the text, and the revision thinks the most.
- So the proxy is not the only cause of an empty reply. With a long text, the revision of the small model can think until the limit, and give no text. With a higher limit, no rewrite came back empty. See "Rewrites that reached the token limit".
- **Cost:** with the skill, Inkling used about 5 times as many thinking tokens for each rewrite. With the 4 empty tries, it used about 6 times as many. With the attempts that the bench made again after a call reached the limit, it used about 8 times as many.
- In 3 rewrites of Inkling with no skill, the writer closed its text with a wrong marker. So the writer's note stayed at the end of the text.

### Rewrites that reached the token limit

This section answers [issue 35](https://github.com/ironblock/skills/issues/35). It looks for the cause of the 4 empty rewrites of Inkling with the skill.

Each of these rewrites failed in its second call. That call corrects the draft after the check. This section calls it the revision.

All calls of this section ran on the faster of the two servers. They used "high" effort, unless this section says otherwise.

- **The same prompts again:** the bench built the prompts of the 4 failed revisions again. Each prompt matched its record exactly. 2 of these prompts were sent again with the same limit of 48,000 tokens, and both reached the limit again.
- **What the model did:** Inkling did not write the same lines again and again. In each of these 2 tries, more than 9 of 10 lines of its thinking occur only once. But it went through the source and the draft several times, and it decided some sentences again.
- Inkling thought for a long time about each "check" line. Then it wrote the whole text in its thinking, and it checked the length of each sentence and each paragraph again. Inkling was still checking when it reached the limit.
- Inkling also counted the words of sentences one at a time. Such counts filled 9% to 21% of the characters of its thinking. But counting words is not the main cost. In one try, Inkling counted words in about 1% of its thinking, and it still reached the limit.
- **Changes to the skill:** a change to the Check section told the writer to correct only the sentences with a fault. The change also told the writer to do each step once. It said that the check counts the words, so the writer does not have to. With this change, 1 of 8 revisions finished.
- A stronger form also told the writer not to check a sentence again unless the writer changed that sentence. It also told the writer not to count words. With it, 0 of 2 revisions finished. With both forms, Inkling still counted words.
- 10 tries cannot show a small effect. They show only that the changes did not make most revisions finish.
- **A very high limit:** with a limit of 200,000 tokens, 2 of 2 revisions stopped by themselves. One used 55,416 tokens. The other used 44,810 tokens, which is under the old limit. So the same prompt can finish under 48,000 tokens in one try and not in another.
- **Medium effort:** with "medium" reasoning effort and the limit of 48,000 tokens, 2 of 2 revisions finished. They used 26,493 and 35,730 tokens. The check found 3 and 1 faults to fix in them. In the same 2 texts at "high" effort with the very high limit, it found 1 and 0.
- In this test, the first drafts came from "high" effort. So this test does not show whether a whole rewrite at "medium" effort fits in 48,000 tokens. One try of each also cannot show an effect on quality.
- **A higher limit:** Inkling rewrote the 4 texts of more than 600 words again, 3 times each. It used the same skill as before, with a limit of 96,000 tokens. None of the 12 rewrites came back empty, and each call stopped by itself. The longest call used 65,861 tokens.
- 7 of the 24 calls used more than 48,000 tokens. 2 of the 7 were first drafts. The 7 calls are in 5 of the 12 rewrites. With the old limit, the first attempt of a call in each of these 5 rewrites would have reached the limit.
- **Changed claims:** the judge found a change in 7 of the 12 rewrites. Two more agents read all 12, as in "Ticket rewrites". Both agents found a real change in 2 of the 12. The agent that checked claim by claim found a change in 7 of the 12.
- In the first test, 8 rewrites of these texts did not come back empty. Both agents found a real change in 2 of the 8. The agent that checked claim by claim found one in 5 of the 8.
- Other agents read 6 of the 8. The agents of this test read the other 2.
- The 8 have fewer rewrites of the two longest texts than the 12. So compare text by text.
- On the two shorter texts, both agents found a change in 2 of 6 rewrites in this test. In the first test, they found one in 0 of 5. On the two longer texts, they found 0 of 6 and 2 of 3.
- On one of the shorter texts, no call used more than 41,000 tokens in either test. Its counts still differed between the two tests. Both agents found a change in 1 of 3 and in 0 of 3.
- The agent that checked claim by claim found one in 3 of 3 and in 2 of 3. So the differences in this section are of the size of the noise. The higher limit did not clearly change the count of changed claims.
- **So:** with a higher limit, each call stopped by itself. The skill makes Inkling think about 5 times as much, and on a long text one call can need more than 48,000 tokens. The changes to the skill did not make most revisions finish, so the skill stays as it is for now.
- Only Inkling was tested. For it, in 12 of 12 rewrites of texts of 628 to 1,158 words, a limit of 96,000 output tokens was enough. If you use the skill with another small reasoning model, also give it a high limit.
- **Changes to the bench:** the limit is now a setting. A call that reaches the limit now counts as failed, even when it has some text. The bench does not send such a call again.
- Before, the bench sent such a call again, up to 3 times. In the first test, 3 of the 7 calls that reached the limit finished when the bench sent them again. With the new rule, the first test would have had 5 empty rewrites, not 4. So counts of empty rewrites from the new bench are not comparable with the old counts.
- Before, the bench also kept a reply that the limit had cut off. No such reply was in the data of "A small open model" and of this section.

### Causes that were less sure than the notes

This section answers [issue 36](https://github.com/ironblock/skills/issues/36). In "Chat summaries" above, Inkling with the skill was less sure of the cause than its notes in 10 of 42 summaries. After the review, it also added statements of what is not known.

- **Three forms of the change**, tested one after the other:
  - **First form:** changes in two sections of `SKILL.md`. In "Sources and guesses", a new rule: give each claim the certainty that your notes or sources give it. Its example states a cause that the evidence confirms. The rule for an open question now starts "When your notes or sources leave a question open".
  - In Check step 4, a new first rule for the items of the review: check whether your notes or sources answer the item. If they do not, leave the text as it is, and name the item in your reply.
  - **Second form:** the first form, with two lines changed. When the notes state a cause as a fact, the writer states it as a fact, with its evidence. The writer writes "confirmed" only when the notes say that a check confirmed it. The rule for a title and a first line no longer gives "The cause is confirmed" and "The cause is a guess" as examples.
  - **Third form:** the second form, and one more sentence: "A question about another thing does not make the cause less sure."
- **The control:** the skill had changed since commit `bfc8d23`. Commit `f939bee` replaced an example, and the check changed. So a control arm used the skill of `main` at commit `316eeab`, with no other change.
- The skill at `bfc8d23` and the control differ in their skill and in their batch. Between them, the count of summaries that were less sure moved by 3, and the length moved by 21 words. So a gap of that size can come from a small change of the skill or from the batch alone.
- **Other changes in the last two arms:** the arms of the second form "with issues 38, 39 and 41" and of the third form also have the changes of "Feedback from a real use". The skill now has the second form with these changes.
- **Method:** as in "Chat summaries". Inkling wrote each of the 7 cases 6 times with each arm, on the faster server.
- Opus wrote each case 6 times with each arm. It wrote 6 more tries with the control and with the second form, in a second batch.
- The harness's own prompt for the revision after the review already tells the writer to add nothing that its notes do not give. So the change of the first form to Check step 4 can show only a small effect here.
- **Second readings:** for four arms of Inkling, fresh reader models read the full text of each summary again. A fresh judge scored the answers and the faults again. The table gives both values, as "first / second".
- The readers of the first 100 words read once. The other two arms of Inkling have one reading.
- The Opus table gives the first reading. Tries 1 to 6 of the Opus control, the first form and the second form were read and judged again.

**Inkling**

| Arm | Summaries | Less sure of the cause | More sure of the cause | What to do | All questions | What to do, first 100 words | Unsupported claims in each summary | Faults in each summary | Words | Thinking tokens for each summary |
|---|---|---|---|---|---|---|---|---|---|---|
| Skill at `bfc8d23` | 42 | 10 / 11 | 0 / 0 | 90% / 85% | 90% / 90% | 46% | 1.6 / 2.1 | 2.4 / 2.3 | 321 | 71,380 |
| Control | 42 | 13 / 13 | 0 / 0 | 90% / 87% | 91% / 91% | 49% | 2.3 / 2.1 | 2.8 / 2.7 | 342 | 80,355 |
| First form | 42 | 3 / 2 | 0 / 0 | 83% / 86% | 90% / 91% | 46% | 1.5 / 1.6 | 2.5 / 2.4 | 339 | 80,733 |
| Second form | 42 | 4 / 3 | 0 / 0 | 86% / 84% | 91% / 89% | 48% | 1.6 / 1.5 | 2.9 / 2.9 | 332 | 76,571 |
| Second form, with issues 38, 39 and 41 | 41 | 4 | 1 | 93% | 93% | 56% | 1.5 | 2.4 | 299 | 76,258 |
| Third form, with issues 38, 39 and 41 | 42 | 5 | 0 | 89% | 92% | 45% | 1.6 | 2.9 | 311 | 77,180 |

**Opus**

| Arm | Summaries | Less sure of the cause | More sure of the cause | What to do | All questions | What to do, first 100 words | Unsupported claims in each summary | Faults in each summary | Words | Thinking tokens for each summary |
|---|---|---|---|---|---|---|---|---|---|---|
| Control | 84 | 4 | 6 | 94% | 94% | 82% | 0.7 | 1.4 | 386 | 7,822 |
| First form | 42 | 0 | 6 | 96% | 95% | 85% | 0.7 | 1.5 | 381 | 7,935 |
| Second form | 84 | 0 | 0 | 92% | 94% | 75% | 0.5 | 1.3 | 378 | 7,755 |
| Second form, with issues 38, 39 and 41 | 42 | 0 | 0 | 91% | 93% | 79% | 0.5 | 1.3 | 384 | 7,989 |
| Third form, with issues 38, 39 and 41 | 42 | 0 | 0 | 95% | 95% | 82% | 0.4 | 1.2 | 374 | 8,198 |

- **Inkling, less sure of the cause:** with the control, 13 of 42 summaries were less sure of the cause than their notes. With each form, 2 to 5 of 41 or 42 were. With the control, such summaries were in 4 cases. With the first and second forms, they were all in one case.
- Over the summaries, the gap is unlikely to come from chance for the first and second forms (p = 0.01 to 0.03). For the third form, p = 0.06.
- Over the cases, the test is weak. The control had such summaries in 4 cases. The first and second forms had fewer in each of them, and 4 of 4 cases gives p = 0.125. The summaries of one case are not independent.
- The judge was consistent on this measure. On the second judging, each arm differed by at most 1 summary.
- The issue asked for at most 2 of 42. The first form met it on one of the two judgings. The second form did not.
- In the remaining case, the notes give a cause with strong evidence, and then list two things that the writer did not check. Both are about other things than the cause. Inkling called the cause "likely" or "not confirmed".
- With the second form and the changes of issues 38, 39 and 41, 4 summaries were less sure of the cause. 3 of them were of another case with the same kind of notes. The third form adds a sentence for this kind of notes.
- **The third form did not help.** With it, 5 of 42 summaries were less sure of the cause than their notes. 3 are in the remaining case, 1 is in the other case with the same kind of notes, and 1 is in a third case.
- The readers of the first 100 words of the third form also scored lower in 6 of 7 cases (p = 0.125). The comparison is the second form with the same other changes.
- So the skill does not have the third form.
- **Opus, the first form:** with it, Opus was more sure of the cause than its notes in 6 of 42 summaries. On the second judging, it was in 4 of 42. With the control, Opus was more sure in 2 of the 42 summaries of the same batch, at both judgings.
- Each of these summaries of the first form said that the cause was confirmed, and its notes did not say that a check confirmed it. The first form added "When the evidence confirms a cause, say so". The control already gave "The cause is confirmed" as an example of a short opening.
- With the control, about 15 of the 42 summaries of the same batch also called the cause confirmed. With the first form, about 18 did. So the second form changed these two lines. None of its 84 summaries said that the cause was confirmed.
- **Opus, the second and third forms:** none of their 168 summaries was more or less sure of the cause than its notes. With the control, 10 of 84 were: 6 more sure and 4 less sure, in 3 cases. Over the summaries, the gap is unlikely to come from chance (p < 0.001).
- Against the 84 summaries of the second form alone, p = 0.002. Over the cases, 3 of 3 gives p = 0.25.
- **What to do, Inkling:** with the first form, the readers answered fewer questions on what to do right. They scored 83% and 86%, against 90% and 87% with the control.
- Two readings of the same summaries differed by up to 5 points. So this test cannot show whether the change lowers this score. A fall of about 4 points is possible.
- The second form scored 86% and 84%. The second form with the changes of issues 38, 39 and 41 scored 93%, and the third form 89%, from one reading each. On all questions, no form made a clear difference.
- **What to do, Opus:** in the full text, the second form scored 92%, against 94% with the control. A second reading of the first batch gave 94% for both arms.
- Most of this gap is in one question of one case, for the group that uses the data. Its key is that the group does not have to act, but some of its data is missing. In both arms, some summaries asked that group to decide whether its work waits for the fix. The notes give no group this decision.
- Also, some readers answered only "nothing", and left out the missing data that the summary gave in the line for their group.
- **First 100 words, Opus:** in the first batch, the second form scored 71%, against 83% with the control. In the second batch, it scored 79%, against 80%. Over both batches, it scored 75% against 82%, lower in 5 cases and higher in 1 (p = 0.22).
- A blind comparison of the starts of the first batch found no change in their order. In both arms, the first request started at about word 49, as a median. This count also takes a line that says that no one has to act as a request. The gap came from how many lines for the groups fit before the cut.
- The third form scored 82%. In one case, it scored 36%: in 3 of 6 tries, two paragraphs about what happened came before the first request. The cut of the first 100 words ended before that request.
- **Statements of what is not known:** the first and second forms did not reduce them for Inkling. A narrow count compared the first draft with the final summary.
- These statements grew in 23 of 42 summaries with the control, and in 25 and 29 of 42 with the first and second forms. With the second form and the changes of issues 38, 39 and 41, they grew in 13 of 41.
- That arm ran in a later batch, so the cause of its lower count is not known. With the third form, in the same batch, they grew in 20 of 42.
- A blind count by agents compared the first form with the skill at `bfc8d23`. It found about the same number of such statements that the notes do not support: about 55 with the first form, against about 50.
- With Opus, these statements grew in 16 of 84 summaries with the control. With the forms of the change, they grew in 4 to 10 of 42 or 84.
- **Unsupported claims and faults:** with each form, the judge found fewer unsupported claims in the summaries of Inkling. It found 1.5 to 1.6 in each summary, against 2.1 to 2.3 with the control. But two judgings of the same summaries differed by up to 0.5. The faults were about the same: 2.4 to 2.9 in each summary, against 2.7 to 2.8.
- With Opus, the first form had about as many unsupported claims and faults as the control. The later forms had fewer of both.
- **Cost:** the change did not change how much Inkling or Opus thought.
- **Faults of the bench:** in 3 summaries, the review reached the limit of 48,000 tokens. In 2 of them, the bench kept the text that the limit cut off. In the third, the review gave no text.
- The bench still sent the revision in all 3. 2 of the 3 summaries are of the first form, and 1 is of the control.
- The bench now counts such a try as failed. With the new rule, 1 try failed. That try is of the second form with the changes of issues 38, 39 and 41, so that arm has 41 summaries.
- The writers of the first form ran in two processes, which overlapped for most of the run. The later arms of Inkling ran two at a time on one server. So the times of the arms cannot be compared. The thinking tokens can.

## Feedback from a real use (2026-12-07)

The skill was used on a real chat post at work. Its details are private. Issues 38 to 41 describe four points of that use with invented examples.

### A test with an invented chat post

- **Notes:** a writer got invented notes for a chat post about a nightly billing job. The notes have three traps:
  - The notes say who asked for the post. The channel wants that line first ([issue 38](https://github.com/ironblock/skills/issues/38)).
  - An alert has a name that is a stack of nouns, like "Invoice Batch Retry Limit Exceeded Error" ([issue 39](https://github.com/ironblock/skills/issues/39)).
  - The team has its own name for the job. The name looks like an idiom, and every reader of the channel knows it ([issue 40](https://github.com/ironblock/skills/issues/40)).
- **Writers:** Claude Opus 5.5 with tools wrote the post 6 times with each of three skills. Each writer could start its own fresh reader, as Check step 4 asks. All 18 writers started one.
  - **Control:** the skill with the change of issue 36, and the change of issue 41.
  - **The change:** the control, and the rules of issues 38 and 39.
  - **A third arm:** the change, and a longer step 4. It also told the writer to give the fresh reader the terms and names of the project (issue 40).
- **Reviewers:** a reviewer got only the skill and a fixed post, as in the real use. Opus reviewed the post 6 times with the control and 6 times with the third arm. The third arm differs from the change only in step 4, which is for a writer.
- The post had the alert name in quotation marks. In a second form of the post, the alert name had no marks. It started the first sentence after the line on who asked for the post. The bullet for billing engineers no longer gave the name.
- **Judge:** Opus read each post, the report of each fresh reader and each review, and answered fixed questions.

### A line that says where the message comes from (issue 38)

- **The change:** a new rule in "Readers": "A line that says where the message comes from, such as "Dana asked me to post this.", is not part of the start. Keep it to one short line. Put it first, unless the user or the channel wants it in another place."
- In Check step 4, the writer tells the fresh reader which line it is.
- **Writers:** all 18 writers put the line first, as one line.
- With the control, no writer told its fresh reader about the line. The fresh reader asked to move the line in 3 of 6 tries.
- With the change and with the third arm, each writer told its fresh reader about the line. No fresh reader asked to move it, in 12 of 12 tries.
- **Reviewers:** with the control, the reviewer asked to move the line in 5 of 6 tries. With the second form of the post, it asked in 4 of 6. With the third arm, it asked in 0 of 6 and in 0 of 6.

### A name that is a stack of nouns (issue 39)

- **The change:** a new rule in "Names": "A name that someone else gave stays as it is, even when it is a stack of nouns. Such a name can be the name of an alert, a class of failures, a product or a document. Put the name in backticks or quotation marks, and say first in plain words what it is."
- Before the change, two rules disagreed on such a name. One rule says to point to a thing by its name. The other says to put at most three nouns in a row.
- **Writers:** all 18 writers kept the name as it is and marked it. Each message first said in plain words what went wrong. No fresh reader asked to break up the name. So the writers did not need the change to keep the name.
- Only 5 of 18 writers also said in plain words what the alert is, just before its name. Of these writers, 0 of 6 had the control, 2 of 6 had the change and 3 of 6 had the third arm.
- **Reviewers:** in the first form of the post, the name was in quotation marks. The judge asked whether the review broke up the name, or called it a stack of nouns. It found such a review in 3 of 6 tries with the control, and in 2 of 6 with the third arm.
- Each review that it counted only called the name a stack of nouns, and kept it. No review of the first form of the post asked to replace or break up the name.
- By a reading of the reviews, 4 of 6 reviews with the third arm asked to say first in plain words what the alert is. With the control, none did.
- With the name unmarked at the start of the first sentence, a narrower question asked whether the review changed the name. The reviewer changed it in 2 of 6 tries with the control, and in 0 of 6 with the third arm.
- In both of those tries, the review kept the name in backticks after the point, but dropped its last word, "Error". In 4 of 6 tries with the control, the review kept the name and asked for plain words first. With the third arm, it did so in 6 of 6.
- 6 tries can show only a large effect. The change is in the skill, because it also settles the conflict between the two rules.

### Terms of the project (issue 40)

- **Writers:** with the control, the writers told their fresh reader in 5 of 6 tries that the job's name is the team's own. Step 4 of the control asks for this: it asks for the terms that each group knows. With the third arm, they did in 6 of 6.
- No fresh reader asked to replace the team's name for the job, in 18 of 18 tries. So the longer step 4 is not needed, and the skill does not have it.
- **Reviewers:** a reviewer with only the skill and the post cannot know which terms are the project's own. Nearly every review in both arms suggested plain words for the team's name. Most did so only if the author confirms what it means.
- Some reviews asked to replace the name, and did not say that it may be the team's own. The judge counted 4 of 12 such reviews with the control, and 7 of 12 with the third arm. The judge did not apply that last part the same way each time.
- The third arm did not change how such a reviewer treats the name.

### One line for the groups with no request (issue 41)

- **The change:** the rule "If you ask nothing of a group, say so" got a second sentence: "In a chat message, one line can cover all such groups: "No one else has to act.""
- **Method:** as in "Causes that were less sure than the notes". Each comparison has the second form of issue 36 with and without the change.
  - **Opus:** it wrote each of the 7 chat cases 6 times with the change. It also wrote each case 6 times with the change and the rules of issues 38 and 39. The comparison is its 84 summaries of the second form.
  - **Inkling, slower server:** it wrote each case 3 times with the second form, and 3 times with the change. Of the pairs of Inkling, only this pair differs only by the change. The first pair of Opus also differs only by the change. But half of its 84 summaries of the second form ran in a later batch.
  - **Inkling, faster server:** the second form, against the second form with the change and the rules of issues 38 and 39. The two arms ran in different batches.
- **Measures:** the words in each summary, and the words in its first 5 lines. The lines that a word search finds with a phrase such as "no action" or "do not need to act", and the summaries that use the words "No one else has to act". The readers' answers on what to do, split into the groups with no request and the groups with a request.

| Writer | Arm | Summaries | Used "No one else has to act" | Words | Words in the first 5 lines | Lines with a no-action phrase | What to do, groups with no request | Same, first 100 words | What to do, groups with a request | Same, first 100 words |
|---|---|---|---|---|---|---|---|---|---|---|
| Opus | Second form | 84 | 0 | 378 | 122 | 0.9 | 95% | 77% | 88% | 68% |
| Opus | The change | 42 | 33 | 365 | 120 | 1.0 | 97% | 83% | 91% | 50% |
| Opus | The change, with issues 38 and 39 | 42 | 35 | 384 | 119 | 1.1 | 93% | 84% | 88% | 67% |
| Inkling, slower server | Second form | 21 | 0 | 328 | 116 | 1.8 | 91% | 46% | 90% | 39% |
| Inkling, slower server | The change | 21 | 5 | 324 | 116 | 1.0 | 94% | 56% | 85% | 22% |
| Inkling, faster server | Second form | 42 | 0 | 332 | 118 | 2.0 | 93% | 54% | 73% | 33% |
| Inkling, faster server | The change, with issues 38 and 39 | 41 | 6 | 299 | 109 | 1.5 | 93% | 63% | 92% | 35% |

- **Lines with a no-action phrase:** the word search misses other words, such as "I ask nothing of you", and it counts lines that only quote a runbook.
- With the second form, Inkling wrote about 2 such lines in each summary. With the change, it wrote 1.0 and 1.5. It seldom used the words of the example. It named several groups in one line instead.
- Opus wrote about one such line in each summary, with or without the change. It used the words of the example in most summaries.
- **The start:** the change did not make the first 5 lines shorter, except in the pair of the faster server. That pair also has other changes, and its arms ran in two batches. There, the first 5 lines were 7% shorter on average, but shorter in only 3 of 7 cases. The whole summaries were 10% shorter, and shorter in 6 of 7 cases.
- **Groups with no request:** the readers of the first 100 words scored higher with the change in each of the 4 comparisons. They scored 5 to 10 points higher. Over the cases, none of these gaps can be told apart from chance (p = 0.13 to 1.0).
- **Groups with a request:** some groups have readers who read only the first 100 words. Only 3 cases have such a question for one of these groups, with one question in each case. So each score of the last column comes from 9 to 36 answers. They went down in two comparisons and stayed about the same in two.
- **So:** with the change, the small model joins the lines for the groups with no request. The readers of those groups did no worse. The issue also asked for a shorter start, but only the pair with other changes showed one.
- The change is in the skill, because with the small model it removes lines, and this test shows no loss. With Opus, the change did not remove lines. It changed the words of the line.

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
