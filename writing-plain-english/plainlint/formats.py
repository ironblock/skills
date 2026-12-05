"""Markup formats. Each format turns its text into Markdown, which document.py reads.

A format is one function: raw text -> (Markdown text, line map). The line map gives, for each line of the
Markdown text, the number of the line of the raw text that it came from, so a finding names the right line.
A function may add lines (a blank line between two blocks, the rule under a table header) or change the
marks on a line. It must not change the words.

To add a format, write one such function and add it to FORMATS. This module needs no package.
"""
import re

CODE_SPAN = re.compile(r"(`[^`\n]*`)")
STAR_BOLD = re.compile(r"(?<![\w*\\])\*(?=\S)([^*\n]+?)(?<=\S)\*(?![\w*])")
BULLET_CHAR = re.compile(r"^(\s*)[•◦▪‣·]\s+")
FENCE = "```"


def markdown(raw):
    return raw, None


def _outside_code(line, change):
    """Apply change to the parts of a line that are not in a code span."""
    return "".join(part if part.startswith("`") else change(part) for part in CODE_SPAN.split(line))


def _separate(lines):
    """Put a blank line between two lines of text, because in these formats a line break ends a line.

    lines is a list of (text, raw line number). Lines of one code block, one table or one quote stay together.
    """
    out, in_code = [], False
    for i, (text, n) in enumerate(lines):
        out.append((text, n))
        if text.strip().startswith(FENCE) and text.strip().count(FENCE) == 1:
            in_code = not in_code
        nxt = lines[i + 1][0] if i + 1 < len(lines) else ""
        together = in_code or (text.lstrip().startswith("|") and nxt.lstrip().startswith("|")) \
            or (text.startswith(">") and nxt.startswith(">"))
        if text.strip() and nxt.strip() and not together:
            out.append(("", n))
    return "\n".join(t for t, _ in out), [n for _, n in out]


def slack(raw):
    """Slack mrkdwn: *bold*, _italic_, ~strike~, `code`, a line that starts with a bullet character, <url|text>."""
    def inline(part):
        part = re.sub(r"<(https?://[^|>\s]+)\|([^>\n]+)>", r"[\2](\1)", part)
        part = re.sub(r"<[@#!][^>\n]*>", "@mention", part)
        part = re.sub(r"(?<![\w~])~(?=\S)([^~\n]+?)(?<=\S)~(?![\w~])", r"~~\1~~", part)
        return STAR_BOLD.sub(r"**\1**", part)

    lines, in_code, quote_rest = [], False, False
    for n, line in enumerate(raw.split("\n"), 1):
        if line.strip().startswith(FENCE) and line.strip().count(FENCE) == 1:
            in_code = not in_code
        elif not in_code:
            if line.startswith(">>>"):          # the rest of the message is a quotation
                quote_rest, line = True, line[3:]
            line = _outside_code(BULLET_CHAR.sub(r"\1- ", line), inline)
            if quote_rest:
                line = "> " + line
        lines.append((line, n))
    return _separate(lines)


JIRA_CODE = re.compile(r"\{(code|noformat)(?::[^}]*)?\}")
JIRA_LIST = re.compile(r"^([*#]+|-)\s+(.*)$")


def jira(raw):
    """Atlassian wiki markup (Jira, Confluence): h1. to h6., *bold*, {{code}}, {code} blocks, {quote}, bq.,
    lists with *, # and -, [text|url], and tables with || and |."""
    def inline(part):
        part = re.sub(r"\{\{(.+?)\}\}", r"`\1`", part)

        def marks(text):
            text = re.sub(r"\{color[^}]*\}|\\\\", "", text)
            text = re.sub(r"\[~([^\]\n]+)\]", r"@\1", text)
            text = re.sub(r"\[([^|\]\n]+)\|([^\]\s|]+)(?:\|[^\]\n]*)?\]", r"[\1](\2)", text)
            text = re.sub(r"\[(https?://[^\]\s|]+)\]", r"<\1>", text)
            return STAR_BOLD.sub(r"**\1**", text)
        return _outside_code(part, marks)

    lines, in_code, in_quote, in_table = [], False, False, False
    for n, line in enumerate(raw.split("\n"), 1):
        add = lambda text: lines.append(((("> " + text) if in_quote and not in_code else text), n))
        if in_code:
            m = JIRA_CODE.search(line)
            if m:
                if line[:m.start()].strip():
                    add(line[:m.start()])
                add(FENCE)
                in_code = False
            else:
                add(line)
            continue
        line = re.sub(r"\{(?:code|noformat)(?::[^}]*)?\}(.+?)\{(?:code|noformat)\}", lambda m: "`" + m.group(1).strip() + "`", line)
        m = JIRA_CODE.search(line)
        if m:                                     # a code block starts on this line
            if line[:m.start()].strip():
                add(inline(line[:m.start()]))
            add(FENCE)
            in_code = True
            if line[m.end():].strip():
                add(line[m.end():])
            continue
        if line.strip() == "{quote}":
            in_quote = not in_quote
            lines.append(("", n))
            continue
        stripped = line.strip()
        if not stripped.startswith("|"):
            in_table = False
        m = JIRA_LIST.match(stripped)
        if re.fullmatch(r"-{4,}", stripped):
            add("---")
        elif re.match(r"h[1-6]\. ", stripped):
            add("#" * int(stripped[1]) + " " + inline(stripped[4:]))
        elif stripped.startswith("bq. "):
            add("> " + inline(stripped[4:]))
        elif m:
            depth = len(m.group(1))
            add("    " * (depth - 1) + ("1. " if m.group(1).endswith("#") else "- ") + inline(m.group(2)))
        elif stripped.startswith("|"):
            header = stripped.startswith("||")
            cells = [c.strip() for c in re.split(r"\|\|?", stripped.strip("|"))]
            if not in_table and not header:       # Markdown needs a header row
                add("|" + " |" * len(cells))
                add("|" + "---|" * len(cells))
            add("| " + " | ".join(inline(c) for c in cells) + " |")
            if not in_table and header:
                add("|" + "---|" * len(cells))
            in_table = True
        else:
            add(inline(line))
    return _separate(lines)


FORMATS = {"markdown": markdown, "slack": slack, "jira": jira}
