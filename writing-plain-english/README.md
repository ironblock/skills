# writing-plain-english

- `SKILL.md` is the skill.
- `references/steps-and-tests.md` holds the rules for steps, tests and done conditions. The skill tells the agent when to read it.
- `check.py` is the check that the skill runs. `plainlint/` holds its code, and `tests/` holds its tests.

## The check

```
python3 check.py NEW.md           # your own text
python3 check.py OLD.md NEW.md    # a rewrite: also compares NEW with OLD
python3 check.py --counts ...     # only the number of findings for each rule
python3 check.py --json ...       # the findings and the sentence lengths as JSON
```

Each finding names its line and its fix. A `fix` finding is a rule that a pattern decides. A `check` finding is a hint.

Exit status: 0 with no `fix` finding, 1 with one or more, and 2 when the check did not run.

`--counts` prints no text of the document, so its output is safe to share when the document is not.

### What it needs

Python 3.10 or later, and the package `markdown-it-py`, which parses the Markdown.

- With [uv](https://docs.astral.sh/uv/) on the machine, nothing else is needed. If Python cannot import the package, the check runs itself again under `uv`, and `uv` gets the package.
- With no `uv`, install the package in a virtual environment: `python3 -m venv .venv && .venv/bin/pip install markdown-it-py`. Then run the check with `.venv/bin/python`.
- With neither, the check stops with status 2 and says so. It never installs anything by itself.

### What it does not check

- A sentence with two ideas, a stiff sentence, and a changed claim. These need a reader.
- The 20-word limit for a step. A pattern cannot tell which sentence is a step.
- Noun stacks, a passive with no actor, and "since" or "as" used for a reason. These need a part-of-speech tagger.
- Idioms and phrasal verbs outside the short lists in `plainlint/words.py`. Add an entry when a real text shows the need.
- Jira wiki markup. The check reads Markdown only.

### Tests

```
uv run --with markdown-it-py python -m unittest discover -s tests
```
