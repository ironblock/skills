#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["markdown-it-py>=3,<5"]
# ///
"""Check a Markdown text against the rules that a pattern can check.

    python3 check.py NEW.md            # your own text
    python3 check.py OLD.md NEW.md     # a rewrite: also compares NEW with OLD
    python3 check.py --counts ...      # only the number of findings for each rule, with no text of the document
    python3 check.py --json ...        # the findings and the sentence lengths as JSON
    python3 check.py --format slack ...  # the markup of the text: markdown (the default), slack or jira

Each finding names its line and its fix. A "fix" finding is a rule that a pattern
decides. A "check" finding is a hint: read the sentence and decide.
The checks do not read code, quotations or block quotes: that text stays as written.

Exit status: 0 with no "fix" finding, 1 with one or more, 2 when the check did not run.

The check needs the package markdown-it-py. If Python cannot import it, the check runs
itself again under `uv`, which gets the package. With no `uv` either, it stops with
status 2 and says what to install. It never installs anything by itself.
"""
import json
import os
import shutil
import statistics
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.realpath(__file__))
if HERE not in sys.path:    # python3 -I does not put the folder of the script on the path
    sys.path.insert(0, HERE)

USAGE = ("usage: check.py [--format NAME] [--counts | --json] NEW.md\n"
         "       check.py [--format NAME] [--counts | --json] OLD.md NEW.md\n"
         "formats: {names}")
DID_NOT_RUN = """check: did not run. It needs the Python package markdown-it-py, and it could not get it.
  With uv (https://docs.astral.sh/uv/):  uv run {me} ...
  With pip, in a virtual environment:    python3 -m venv .venv && .venv/bin/pip install markdown-it-py && .venv/bin/python {me} ...
Do not report that the check passed."""
STATUS_FILE = "PLAINLINT_STATUS_FILE"   # set for the run under uv: the path where that run writes its exit status


def read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except (OSError, UnicodeDecodeError) as e:
        print(f"check: cannot read {path} ({type(e).__name__})", file=sys.stderr)
        return None


def run_under_uv(argv):
    """Run this file again under uv. The status of that run, or None when uv is missing or could not start it."""
    uv = shutil.which("uv")
    if not uv or os.environ.get(STATUS_FILE):
        return None
    with tempfile.TemporaryDirectory() as d:
        status = os.path.join(d, "status")
        subprocess.run([uv, "run", "--quiet", os.path.abspath(__file__), *argv], env=dict(os.environ, **{STATUS_FILE: status}))
        if os.path.exists(status):
            with open(status) as f:
                return int(f.read())
    return None


def report(paths, texts, mode, fmt="markdown"):
    from plainlint import compare, document, rules
    new = document.parse(texts[-1], fmt)
    findings = rules.check(new)
    if len(paths) == 2:
        findings += compare.check(document.parse(texts[0], fmt), new)
    findings.sort(key=lambda f: (f.level != "fix", f.line))
    fixes = sum(f.level == "fix" for f in findings)
    head = f"{paths[-1]}: {fixes} to fix, {len(findings) - fixes} to check"
    lengths = [s.words() for _, s in new.sentences("paragraph", "item")]
    if mode == "json":
        print(json.dumps({"file": paths[-1], "fix": fixes, "check": len(findings) - fixes, "sentence_lengths": lengths,
                          "findings": [f.__dict__ for f in findings]}, indent=1, ensure_ascii=False))
    elif mode == "counts":
        print(f"{head}; {len(texts[-1].split())} words, {len(lengths)} sentences, "
              f"median sentence {statistics.median(lengths) if lengths else 0:g} words")
        if len(paths) == 2:
            print(f"source: {len(texts[0].split())} words")
        counts = {}
        for f in findings:
            counts[(f.level, f.rule)] = counts.get((f.level, f.rule), 0) + 1
        for (level, rule), n in counts.items():
            print(f"{level:5} {rule:18} {n}")
    else:
        print(head)
        for f in findings:
            where = f"L{f.line}" if f.line else "-"
            print(f"{f.level:5} {where:5} {f.rule:18} {f.text}")
    return 1 if fixes else 0


def main(argv):
    from plainlint.formats import FORMATS   # this module needs no package
    args, fmt = [], "markdown"
    it = iter(argv)
    for a in it:
        if a == "--format":
            fmt = next(it, "")
        elif a.startswith("--format="):
            fmt = a.split("=", 1)[1]
        else:
            args.append(a)
    flags = [a for a in args if a.startswith("--")]
    paths = [a for a in args if not a.startswith("--")]
    if len(paths) not in (1, 2) or len(flags) > 1 or any(f not in ("--json", "--counts") for f in flags) or fmt not in FORMATS:
        print(USAGE.format(names=", ".join(FORMATS)), file=sys.stderr)
        return 2
    try:
        import markdown_it  # noqa: F401
    except ImportError:
        status = run_under_uv(argv)
        if status is None:
            print(DID_NOT_RUN.format(me=os.path.basename(__file__)), file=sys.stderr)
            return 2
        return status
    texts = [read(p) for p in paths]
    status = 2 if None in texts else report(paths, texts, flags[0][2:] if flags else "text", fmt)
    if os.environ.get(STATUS_FILE):
        with open(os.environ[STATUS_FILE], "w") as f:
            f.write(str(status))
    return status


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Exception:           # an error must not give status 1, which means "a finding to fix"
        import traceback
        traceback.print_exc()
        print("check: did not run, because of the error above. Do not report that the check passed.", file=sys.stderr)
        sys.exit(2)
