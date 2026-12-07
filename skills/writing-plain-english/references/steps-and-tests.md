# Steps, tests and done conditions

Read this when the text has steps, a test, or conditions for when work is done. The rules of the skill still apply.

## Steps

- A step has one action, in the imperative: "Run `make check`."
- Put the condition first: "If the build fails, restore the old image."
- State an expected result after the step that gives it: "The command prints `ok`."
- Give each branch its own block: "**If the cache is cold:**", then its steps. The steps of two branches do not share a list.
- Put a risk in the step that has it, after the command or the condition. Start it with "Caution:" when the step can lose data or cannot be undone: "Run `drop-spool`. Caution: this command deletes each waiting job."

## Done conditions and tests

A done condition is a state that a person can check, not an action. Write it in this order: the trigger, the named thing, one result.

| Case | Form | Example |
|---|---|---|
| An event | When …, | "When the spool is full, the scheduler holds each new job." |
| A state that continues | While …, | "While an export runs, the scheduler does not stop it." |
| A failure | If …, | "If the disk write fails, the job exits with code 3." |
| Always true | no trigger | "The export includes archived records." |

- When a test has one setup and several results, state the setup once, and indent the results under it. End the setup line with "and:", or make it the trigger: "When the spool is full and one job waits:".
- In your own text, write "must" and "must not" for a rule. In a rewrite, keep the modal verb of the source.
