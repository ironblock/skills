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
import re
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
        with open(path, encoding="utf-8-sig") as f:    # -sig: a byte order mark at the start is not text
            return f.read()
    except (OSError, UnicodeDecodeError) as e:
        print(f"check: cannot read {path} ({type(e).__name__})", file=sys.stderr)
        return None


def open_fds(argv):
    """The open file descriptors that a path such as /dev/fd/63 names. The shell gives such a path for <(...)."""
    fds = []
    for a in argv:
        m = re.fullmatch(r"/(?:dev|proc/self)/fd/(\d+)", a)
        try:
            if m and os.fstat(int(m.group(1))):
                fds.append(int(m.group(1)))
        except OSError:
            pass
    return fds


def run_under_uv(argv):
    """Run this file again under uv. The status of that run, or None when uv is missing or could not start it."""
    uv = shutil.which("uv")
    if not uv or os.environ.get(STATUS_FILE):
        return None
    with tempfile.TemporaryDirectory() as d:
        status = os.path.join(d, "status")
        subprocess.run([uv, "run", "--quiet", os.path.abspath(__file__), *argv], env=dict(os.environ, **{STATUS_FILE: status}),
                       pass_fds=open_fds(argv))   # the run under uv must be able to read /dev/fd/63 too
        if os.path.exists(status):
            with open(status) as f:
                return int(f.read())
    return None


def finish(status):
    """Give back the status. The run under uv also writes it to the file that the first run reads."""
    if os.environ.get(STATUS_FILE):
        with open(os.environ[STATUS_FILE], "w") as f:
            f.write(str(status))
    return status


def emit(text):
    """Print the text. A reader that stops early, as `| head` does, is not an error: the rest of the text is dropped."""
    try:
        print(text)
        sys.stdout.flush()
    except BrokenPipeError:
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())


def report(paths, texts, mode, fmt="markdown"):
    from plainlint import compare, document, rules
    new = document.parse(texts[-1], fmt)
    if len(paths) == 2:
        old = document.parse(texts[0], fmt)
        findings = compare.kept_latin(old, new) + compare.check(old, new) + rules.not_read(old, " of the source")
    else:
        findings = rules.check(new)
    findings += rules.not_read(new)
    findings.sort(key=lambda f: (f.level != "fix", f.line))
    fixes = sum(f.level == "fix" for f in findings)
    head = f"{paths[-1]}: {fixes} to fix, {len(findings) - fixes} to check"
    lengths = [s.words() for _, s in new.sentences("paragraph", "item")]
    count_words = compare._words   # the count of the "longer" finding, so the two counts agree
    if mode == "json":
        data = {"file": paths[-1], "fix": fixes, "check": len(findings) - fixes, "sentence_lengths": lengths,
                "findings": [f.__dict__ for f in findings]}
        out = [json.dumps(data, indent=1, ensure_ascii=False)]
        try:
            out[0].encode(sys.stdout.encoding or "utf-8")
        except (UnicodeEncodeError, LookupError):     # the output cannot hold a character: write it as a JSON escape
            out = [json.dumps(data, indent=1)]
    elif mode == "counts":
        out = [f"{head}; {count_words(new.raw)} words, {len(lengths)} sentences, "
               f"median sentence {statistics.median(lengths) if lengths else 0:g} words"]
        if len(paths) == 2:
            out.append(f"source: {count_words(old.raw)} words")
        counts = {}
        for f in findings:
            counts[(f.level, f.rule)] = counts.get((f.level, f.rule), 0) + 1
        out += [f"{level:5} {rule:18} {n}" for (level, rule), n in counts.items()]
    else:
        out = [head]
        for f in findings:
            where = f"L{f.line}" if f.line else "-"
            out.append(f"{f.level:5} {where:5} {f.rule:18} {f.text}")
    emit("\n".join(out))
    return 1 if fixes else 0


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):   # in an output that is not UTF-8, a character that it cannot hold is an escape
        sys.stdout.reconfigure(errors="backslashreplace")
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
    return 2 if None in texts else report(paths, texts, flags[0][2:] if flags else "text", fmt)


if __name__ == "__main__":
    try:
        status = main(sys.argv[1:])
    except Exception:           # an error must not give status 1, which means "a finding to fix"
        import traceback
        traceback.print_exc()
        print("check: did not run, because of the error above. Do not report that the check passed.", file=sys.stderr)
        status = 2
    sys.exit(finish(status))   # on each path, so that the first run does not say that the package is missing
