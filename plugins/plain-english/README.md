# plain-english

A skill for writing or rewriting text that a person will read without your session. Such text can be a ticket, a pull request description, a review comment, a chat message or a report. In a rewrite, the skill keeps the claims of the source.

The skill runs `check.py`, a check for the faults that a pattern can find. The check needs Python 3.10 or later and the package `markdown-it-py`. With `uv` on the machine, `uv` gets the package. If the check cannot run, the skill does the work of the check by reading.

To install it in Claude Code, run this command:

```text
/plugin install plain-english --marketplace ironblock/skills
```

As a plugin, the skill has the name `plain-english:plain-english`.

The documentation of the check, its tests, and the results of the tests of the skill are in [ironblock/skills](https://github.com/ironblock/skills).
