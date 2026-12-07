# writing-plain-english

The skill is in `skills/writing-plain-english/`:

- `SKILL.md` is the skill.
- `references/steps-and-tests.md` holds the rules for steps, tests and done conditions. The skill tells the agent when to read it.
- `check.py` is the check that the skill runs. `plainlint/` holds its code.

The tests of the check are in `tests/writing-plain-english/`. The results of the tests of the skill are in `results/writing-plain-english.md`.

## The check

```
python3 check.py NEW.md           # your own text
python3 check.py OLD.md NEW.md    # a rewrite: also compares NEW with OLD
python3 check.py --counts ...     # only the number of findings for each rule
python3 check.py --json ...       # the findings and the sentence lengths as JSON
python3 check.py --format slack ...   # the markup of the text: markdown (the default), slack or jira
```

Each finding names its line and its fix. A `fix` finding comes from a rule that a pattern decides. A `check` finding is a hint.

Exit status: 0 with no `fix` finding, 1 with one or more, and 2 when the check did not run.

`--counts` prints only the numbers, and no text of the document.

It counts the words of the text as written, as the `longer` finding of a rewrite does. So a code block, a URL or a Jira tag counts too. A mark with no letter or digit, such as a list mark or a table rule, is not a word. The median sentence length counts only the words of the prose.

### Formats

Markdown is the default. `--format slack` reads Slack mrkdwn, and `--format jira` reads Atlassian wiki markup (Jira, Confluence). In both, each line is its own block.

A bold label on a line of its own is a heading. An emoji or a colon can come before or after the bold text, as in `🚨 *Impact*` or `*Status*:`. The heading keeps the words of the label and not the emoji.

In Markdown, a label and a line of text right under it, with no blank line between them, are one paragraph. Only a bold title with no colon and no emoji, such as `**What happened**`, is a heading there.

In Jira text, the title of a `{panel}` is a heading, and the text in the panel is read. `{color}` and `{anchor}` show no text. An emoticon such as `(/)` or `;)` is an icon, as Jira shows it. So in a sentence, it is not a word, an aside or a semicolon.

In Jira text, a `(?)` or `(!)` after a word ends a sentence, as a question mark or an exclamation mark does. In a link target or a URL, an emoticon stays as written.

Each format is one function in `plainlint/formats.py` that turns its text into Markdown and keeps the line numbers. To add a format, write that function and add it to `FORMATS`.

### What it needs

Python 3.10 or later, and the package `markdown-it-py`, which parses the Markdown.

- With [uv](https://docs.astral.sh/uv/) on the machine, nothing else is needed. If Python cannot import the package, the check runs itself again under `uv`, and `uv` gets the package.
- With no `uv`, install the package in a virtual environment: `python3 -m venv .venv && .venv/bin/pip install markdown-it-py`. Then run the check with `.venv/bin/python`.
- With neither, the check stops with status 2 and says so. It never installs a package into your Python.

### What it does not check

The check finds only what a pattern can find. This list names each rule that only a reader can check, by the section of `SKILL.md` that holds it. Step 5 of the Check section in `SKILL.md` holds the main items, because the skill folder does not hold this file.

- Readers: each rule, because the check does not know the readers.
- Sentences:
  - one idea in each sentence, a split at the link word, and no stiff sentence.
  - at most 20 words in a sentence that tells the reader what to do, or what must be true. A pattern cannot tell which sentences those are.
  - the word limit in a heading or a table cell. The check counts the words of paragraphs and list items only.
  - whole sentences, with their articles and the word "that", and the words that a short form leaves out.
  - the actor as the subject, at most three nouns in a row, and a modifier next to its noun. These need a part-of-speech tagger.
  - the noun in place of "It", "This" or "That", a result in its own sentence, and at most one aside in brackets. The check gives a hint only for some forms of these.
- Words:
  - an unusual word. The check has no list of unusual words.
  - an idiom, slang or a phrasal verb outside the short lists in `plainlint/words.py`. Add an entry when a real text shows the need.
  - a verb used as a noun, such as "the ask".
  - "since", "as" or "once" between two clauses, and "while" for a contrast. A pattern cannot tell a reason or a contrast from a time.
  - a date or a time in a short form, such as "3/4" or "EOD tomorrow".
  - the fact that a row of the table needs, such as the year of "3/4". In a rewrite, the fact must come from the source.
  - a negative question with no contraction, such as "Is the job not running?".
- Text that stays exactly as written: each rule. In a rewrite, the check finds a missing code span or number.
- Names: each rule. The check gives a hint only for some forms of "the fix above".
- Lists: each rule.
- Sources and guesses: each rule.
- Rewriting: each rule. The check finds a missing number, code span or link. It counts hedges, conditions and link words, but an equal count does not prove an equal claim.
- `references/steps-and-tests.md`: each rule.
- Each `check` finding. A `check` finding is only a hint.

The check has a format only for Markdown, Slack and Jira. The check reads a text in any other markup as Markdown, so some findings will be wrong.

In Jira text, the check knows only the macros `{code}`, `{noformat}`, `{quote}`, `{panel}`, `{info}`, `{note}`, `{tip}`, `{warning}`, `{color}` and `{anchor}`. It reads any other macro, such as `{expand}` or `{status}`, as text.

The check reads a list of up to 49 levels. In a deeper list, the check does not read the lines from the item that is too deep to the end of the text. A `not-read` hint names those lines. When the list is in a block quote, the check reads the text after the quote.

### Known bugs

- A sentence that starts with a lowercase name, such as `npm` or `jq`. The check cannot tell it from a sentence that goes on after an abbreviation, so it joins the two sentences.
- In the comparison of a rewrite with its source, a decimal with no leading zero, such as `.5`. The check reads it as no number. A sign after a letter, as in `UTC-5`, is not a number either, so a change to `UTC+5` gives no finding.
- Steps numbered "Step 1:" in the source that become a numbered list in the rewrite. The check reports the numbers as missing.
- Backticks in a Jira text. Jira shows them as they are, but the comparison of a rewrite with its source tells the writer to add them.
- An arrow in a path in a menu gets a fix when no word near the path shows a menu, as in `Account → Keys has the key`. The check sees a path only after a word such as "Open" or "In", before a word such as "page", or after "Settings". A name with a number, such as `S3`, also gives a fix, because `V1 → V2` is a change and not a path.
- Some negative questions get the fix "Does not" in place of a fix that moves the "not". Examples are `Doesn't Postgres retry?` and `What doesn't the job retry?`. The meaning stays, but the word order is wrong. A name after the contraction can be a verb, as in `Can't SSH in?`, so the check does not read it as the subject.
- A question at the end of a statement with no comma before it, as in `The job is running isn't it?`. The check gives the fix "is not", and not the fix that takes out the question at the end.
- A suggestion in the form of a question, such as `Why don't you restart the job?`. The check gives the literal fix "Why do you not restart the job?". A plain form is a request: "Please restart the job."
- A text with no full stops, such as plain notes. The check reads several lines as one sentence. Then the check can report a long sentence, or two asides in brackets in one sentence. Only a title line at the start, such as `RUN METADATA`, is split off.
- A run of more than 25 initials with full stops, as in `A.B.C.`, ends a sentence. The check looks for an abbreviation only in the 50 characters before a full stop.

### Tests

From the root of the repository:

```
uv run --with markdown-it-py python -m unittest discover -s tests/writing-plain-english
```
