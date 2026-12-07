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

### Formats

Markdown is the default. `--format slack` reads Slack mrkdwn, and `--format jira` reads Atlassian wiki markup (Jira, Confluence). In both, each line is its own block.

Each format is one function in `plainlint/formats.py` that turns its text into Markdown and keeps the line numbers. To add a format, write that function and add it to `FORMATS`.

### What it needs

Python 3.10 or later, and the package `markdown-it-py`, which parses the Markdown.

- With [uv](https://docs.astral.sh/uv/) on the machine, nothing else is needed. If Python cannot import the package, the check runs itself again under `uv`, and `uv` gets the package.
- With no `uv`, install the package in a virtual environment: `python3 -m venv .venv && .venv/bin/pip install markdown-it-py`. Then run the check with `.venv/bin/python`.
- With neither, the check stops with status 2 and says so. It never installs a package into your Python.

### What it does not check

- A sentence with two ideas, a stiff sentence, and a changed claim. These need a reader.
- The 20-word limit for a step. A pattern cannot tell which sentence is a step.
- Noun stacks, a passive with no actor, and "since" or "as" used for a reason. These need a part-of-speech tagger.
- Idioms and phrasal verbs outside the short lists in `plainlint/words.py`. Add an entry when a real text shows the need.
- Markup that it has no format for. A text in another markup is read as Markdown, so some findings will be wrong.

### Known bugs

- A sentence that starts with a lowercase name, such as `npm` or `jq`. The check cannot tell it from a sentence that goes on after an abbreviation, so it joins the two sentences.
- In the comparison of a rewrite with its source, a decimal with no leading zero, such as `.5`. The check reads it as no number. A sign after a letter, as in `UTC-5`, is not a number either, so a change to `UTC+5` gives no finding.
- Steps numbered "Step 1:" in the source that become a numbered list in the rewrite. The check reports the numbers as missing.
- Backticks in a Jira text. Jira shows them as they are, but the comparison of a rewrite with its source tells the writer to add them.
- An arrow in a path in a menu gets a fix when no word near the path shows a menu, as in `Account → Keys has the key`. The check sees a path only after a word such as "Open" or "In", before a word such as "page", or after "Settings". A name with a number, such as `S3`, also gives a fix, because `V1 → V2` is a change and not a path.
- Some negative questions get the fix "Does not" in place of a fix that moves the "not". Examples are `Doesn't Postgres retry?` and `What doesn't the job retry?`. The meaning stays, but the word order is wrong. A name after the contraction can be a verb, as in `Can't SSH in?`, so the check does not read it as the subject.

### Tests

From the root of the repository:

```
uv run --with markdown-it-py python -m unittest discover -s tests/writing-plain-english
```
