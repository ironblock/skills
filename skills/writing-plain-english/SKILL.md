---
name: writing-plain-english
description: Use when writing or rewriting text that a person will read without your session, such as a ticket, pull request description, review comment, chat message, summary, usage guide or report. Use it for readers of English as a second language or through machine translation, and for mixed readers such as specialists and managers. Also use when a draft has long sentences, semicolons, arrows used as verbs, idioms, noun stacks, a bullet for every sentence, or references like "the fix above".
---

# Plain English for a reader who was not there

The reader has your text, but not your session. Many readers read English as a second language, and some read it through machine translation.

**Core principle:** each sentence has only one reading. To get that, you change the words. Words that are clear to this reader come before the words of the source. The claims of the source do not change.

This skill has two jobs. When you write your own text, you choose what it says. When you rewrite a text, its claims are fixed, and you change its words and its structure.

When the text has steps, a test, or conditions for when work is done, read [references/steps-and-tests.md](references/steps-and-tests.md) first.

## Readers

These rules are for your own text. In a rewrite, the source decides the order and the terms, even for mixed readers. If a group needs another order, say so in your reply.

- Before you write, name the groups that will read the text, and what each group must do with it.
- Find which terms every group knows:
  1. If the user, a template or the project says who reads the text and which terms they know, use that.
  2. Otherwise, if you can ask the user, ask before you write. List the terms that you want to use with no explanation, and ask which of them every reader knows.
  3. Otherwise, treat only the common terms of the field as known.
- In your reply, list the terms that you treated as known.
- Start with what every group needs, in this order:
  1. What happened or what was decided, and whether it is still a problem.
  2. What you ask of each group. If you ask nothing of a group, say so. In a chat message, one line can cover all such groups: "No one else has to act."
  3. The cause or the reason in one sentence, and how sure you are of it.
- A line that says where the message comes from, such as "Dana asked me to post this.", is not part of the start. Keep it to one short line. Put it first, unless the user or the channel wants it in another place.
- Write that start in words that every group knows. Say a stage, a service or a team in plain words, and put its name after: "the step that removes duplicate rows (`dedupe`)".
- Put an identifier after the point, not before it. Write "The nightly load failed for 3 of 12 tables (run `r-0417`)", not "Run `r-0417`: the load failed".
- Put the detail for one group after the start, under a label that names the group.
- In a chat message, keep the start to about five lines, because many readers stop there. After the start, give only the evidence that a reader needs to trust the cause. Leave out the rest of your notes.
- When a template or the project gives the headings, use those headings in that order.

## Sentences

- Put one idea in each sentence.
- A sentence that tells the reader what to do, or what must be true, has at most 20 words. Any other sentence has at most 25.
- A paragraph has at most 4 sentences.
- Write whole sentences, with a subject and a verb. Keep the articles and the word "that": "The log shows that the job failed."
- Write the words that a short form leaves out, when the text around it gives them. "Same for the retry path." becomes "The retry path has the same fault." When the text does not give them, keep the short form and name it in your reply.
- When the source or your session names the actor, make it the subject: "The scheduler retries the job", not "The job is retried".
- When "It", "This" or "That" stands for a thing in the sentence before, write the noun: "This limit is…", or the name again.
- Put at most three nouns in a row, and say how they relate. Write "rules that give each run its own directory", not "per-run directory allocation rules".
- Keep a modifier with its noun: "jobs that write large files failed". Do not move it into a sentence of its own.
- Give a result its own sentence with a subject. "…, making the cache stale" becomes "This change makes the cache stale."
- Put at most one aside in brackets in a sentence.
- When you split a sentence, split it at its link word, and start the second sentence with that word: "The disk filled. So the upload stopped."
- If the plain form sounds stiff, restructure the sentence. "The cost of a miss of the cache" becomes "what a cache miss costs". Do not put the idiom back.

## Words

| Instead of | Write |
|---|---|
| an unusual word, an idiom or slang ("footgun", "moat", "runs long") | a common word with its literal meaning |
| a generic phrasal verb ("look into", "figure out", "end up") | one verb ("investigate", "find", "become") |
| a verb used as a noun ("the ask", "a repro") | the noun ("the request", "a reproduction") |
| "since", "as" or "once" between two clauses | "because" for a reason, and "when" or "after" for a time |
| "while" for a contrast | "although" |
| "per" ("a per-job limit", "per the design note") | "a limit for each job", "as the design note says" |
| "e.g.", "i.e.", "etc." | "for example", "that is", and the items by name |
| "~200ms", "3/4", "EOD tomorrow" | "about 200 ms", "2026-03-04", "17:00 JST on 2026-03-05" |
| "isn't", "Isn't the job running?" | "is not", "Is the job running?" |
| a semicolon, or an arrow used as a verb ("Disk full → upload stopped") | two sentences, or "When the disk is full, the upload stops." |

Some rows need a fact, such as the year of "3/4", the time zone of "EOD" or the items that "etc." stands for. In a rewrite, take the fact only from the source. If you do not have the fact, keep the short form, and name it in your reply.

## Text that stays exactly as written

- Code: commands, paths, flags, identifiers and error text, in backticks. Keep the spelling and the case of an identifier.
- Quotations.
- Numbers and units: "40 requests per second".
- The terms of the project and the field (API, CI, PR). This includes a phrasal verb that names a command or an action, such as "roll back" or "check out". Its noun form is the noun: "the rollback".
- A hedge and its place: "may", "might", "likely", "only". Keep "only" next to the word that it limits.

## Names

- Point to a thing by its name. Write "the retry fix in #12", not "the fix above".
- A name that someone else gave stays as it is, even when it is a stack of nouns. Such a name can be the name of an alert, a class of failures, a product or a document. Put the name in backticks or quotation marks, and say first in plain words what it is.
- Use one name for one thing. Qualify a word instead of changing it: "code review".
- Say a new thing in plain words. Do not coin a label for the reader to learn.
- A term needs no explanation when every group of readers knows it. A term also needs none when the project defines it where every reader looks: the README, the docs, a glossary or the code.
- Explain any other term in one clause the first time. This includes a code or label that only your session knows, such as "N3" or "audit #11".

## Lists

- Use a list for parallel items: steps, conditions, requirements, findings and options. Put one item in each bullet.
- Keep reasoning in sentences. A reason, a comparison or a result stays next to its claim, joined by "because", "but" or "so".
- When one opening line governs several items, write it once, end it with a colon, and indent the items under it.
- Number a list only when the order matters.
- End a bullet that is a whole sentence with a full stop.

## Sources and guesses

These rules are for your own text. In a rewrite, the source decides how each claim is known: keep each source and each hedge that it gives, and add none.

- Name the source of a claim in its sentence: the person, file, log, run or ticket. Write "`deploy.log` shows that the job failed", not "Observed: the job failed".
- Mark a guess or an assumption in plain words, and say what it rests on: "The two timings suggest that the cache is cold."
- Give each claim the certainty that your notes or sources give it. When they state a cause as a fact, state it as a fact, with its evidence: "`deploy.log` shows that the disk was full." Write "confirmed" only when they say that a check confirmed it.
- When your notes or sources leave a question open, state it as one: "It is not known whether a restart clears the queue."
- For a fact that you checked, name the check: "`make check` passes at `4f2c1aa`."
- A title and a first line follow these rules too. A short opening can say how sure you are, in the words of your notes or sources, and the evidence comes after.

## Rewriting

A rewrite has the claims of its source, under the headings of its source, in the order of its source. Each claim keeps its hedge, condition, scope, source, number and link, with the same force. Everything else in the rewrite also comes from the source: each step, section, link word, definition and name. The rewrite starts where the source starts, and it is about as long.

For each sentence of the source:

1. If a word or phrase breaks a rule in Sentences or Words, change that word or phrase.
2. If the sentence is within the word limit and holds one idea, keep its structure.
3. Otherwise, if you can tell which clause each phrase belongs to, split the sentence at the link word. Repeat the hedge, condition and source on each piece.
4. Otherwise, keep the sentence whole, and name it in your reply.

Change the structure in these cases:

- If a sentence holds parallel items, make a list from them.
- If a heading or a bold label breaks a word rule, change it. Keep its number. Do not change it when the text points to it by its words, or when it comes from a template or the project.
- If the source has labels of its own, such as "Verified:", keep them. If it has a marker such as [V] or [I], write the word that the marker stands for.
- If the source shows that two names mean one thing, say so once.
- If a term is not explained in the source or the project, keep it and name it in your reply.
- If a word has two possible meanings and the source does not show which, keep the word.
- If nothing needs a change, return the text unchanged and say so in your reply.

| Thought | What to do |
|---|---|
| "This sentence is short and clear, so I will leave it." | Check its words against Sentences and Words. Keep its structure. |
| "The author chose this word." | The reader did not. Change it, unless it is in "Text that stays exactly as written". |
| "The plain form sounds stiff." | Restructure the sentence. |
| "The reader needs a summary first." | The title and the first section of the source give it. |
| "A 'so' makes this clearer." | A link word that the source does not have is a new claim. |

## Check

1. Run the check.
   - Your own text: `python3 <this skill's folder>/check.py NEW.md`
   - A rewrite: `python3 <this skill's folder>/check.py OLD.md NEW.md`
   - If the text is not Markdown, add its format: `--format slack` for a Slack message, or `--format jira` for Atlassian wiki markup.
   - If you cannot run commands, or the check did not run, do the work of the check by reading:
     - Check the text against Sentences and Words.
     - Look for a phrase such as "the fix above". Point to the thing by its name.
     - In a rewrite, check that each number, code span and link of the source is also in the rewrite.
     - In your reply, say that the check did not run. If it printed what it needs, tell the user.
2. Do what each "fix" line says. There are two exceptions:
   - If a sentence must stay whole, keep that sentence as it is. Name that sentence in your reply.
   - If a fix needs a fact that you do not have, keep the words that the fix line quotes. Name those words in your reply. For example, keep "etc." when you do not know the items that "etc." stands for.
3. Read each "check" line and decide. A "check" line is a hint.
4. Get a reader who was not there. What you know hides the gaps in the text from you.
   - If the text has more than about 100 words and you can start a subagent, start one. Ask it to list where a reader could misread the text, could not tell what to do, or would find a contradiction. Ask it not to suggest new content.
   - Put the text itself in the prompt of the subagent. Add only the groups of readers, the terms that each group knows, and what the text is for. Do not give it a path, your notes, your sources or this skill.
   - If the text has a line that says where the message comes from, tell the subagent which line it is. That line stays as written.
   - The subagent did not see your notes or sources. For each item, first check whether your notes or sources answer it. If they do not, leave the text as it is, and name the item in your reply.
   - Change the text only where an item shows a real problem and your notes or sources support the change. Do not add a claim, a request, an explanation or a statement about what is not known, unless your notes or sources give it.
   - In your reply, say which items you did not take.
   - If the text is shorter, or you cannot start a subagent, read it again as someone who was not there. In your reply, say that no fresh reader read the text.
5. Read the text again against Sentences, Words and Names. The check finds only some of their faults, so "0 to fix" does not mean that the text is done. Look most for:
   - a sentence with two ideas, or a stiff sentence.
   - a step or a rule of more than 20 words.
   - a noun stack, a passive with a known actor, or "It" or "This" for a thing in the sentence before.
   - an unusual word, an idiom or a phrasal verb.
   - in your own text: a term with no explanation, or a guess that reads as a fact.
   - in a rewrite: a changed claim, hedge, condition or order.

## Example of a rewrite

Before:

> The export job dies at ~02:00 since the nightly migration; deploy.log shows `ENOSPC` on /var/spool and Dana says the spool was resized last week, so probably the resize dropped the quota override but that's a guess. Two options: (a) restore the override — smallest change but it hides the growth — or (b) move the spool to the data volume, which fixes the growth and needs a restart window. Done when a test with a full spool and one job waiting holds the job until there's room and doesn't kill the running export, and `make check` passes.

After:

> The export job has failed at about 02:00 since the nightly migration.
>
> - `deploy.log` shows `ENOSPC` on `/var/spool`.
> - Dana says that the spool was resized last week.
>
> So the resize probably dropped the quota override. This cause is a guess.
>
> There are two options:
>
> - (a) Restore the quota override.
> - (b) Move the spool to the data volume.
>
> Option (a) is the smallest change, but it hides the growth. Option (b) fixes the growth, and it needs a restart window.
>
> The work is done when:
>
> - a test covers a full spool with one job waiting, and:
>   - the job is held until the spool has room.
>   - the running export is not killed.
> - `make check` passes.

The findings and the options are parallel, so they are lists. The guess about the cause and the comparison of the options are reasoning, so they stay in sentences. The source has no headings and no steps, so the rewrite adds none.
