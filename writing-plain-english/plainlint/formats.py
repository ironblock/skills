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


DELIMITER_ROW = re.compile(r"^\s*\|?\s*:?-+:?\s*(?:\|\s*:?-+:?\s*)*\|?\s*$")   # the |---|---| row under a table header


def _separate(lines):
    """Put a blank line between two lines of text, because in these formats a line break ends a line.

    lines is a list of (text, raw line number). Lines of one code block, one table or one quote stay together.
    A table starts at a row with a delimiter row under it. Other lines that start with "|" are lines of text.
    """
    out, in_code, in_table = [], False, False
    for i, (text, n) in enumerate(lines):
        out.append((text, n))
        if text.strip().startswith(FENCE) and text.strip().count(FENCE) == 1:
            in_code = not in_code
        nxt = lines[i + 1][0] if i + 1 < len(lines) else ""
        in_table = text.lstrip().startswith("|") and (in_table or ("|" in nxt and bool(DELIMITER_ROW.match(nxt))))
        together = in_code or (in_table and nxt.lstrip().startswith("|")) \
            or (text.startswith(">") and nxt.startswith(">"))
        if text.strip() and nxt.strip() and not together:
            out.append(("", n))
    return "\n".join(t for t, _ in out), [n for _, n in out]


SLACK_LINK = re.compile(r"<(https?://[^|>\s]+)\|([^>\n]+)>")
SLACK_MENTION = re.compile(r"<[@#!][^>\n]*>")
SLACK_STRIKE = re.compile(r"(?<![\w~])~(?=\S)([^~\n]+?)(?<=\S)~(?![\w~])")
INNER_STAR = re.compile(r"(?<=\w)\*(?=\w)")                       # "2*1024": Slack shows it as written
LEADING_HASH = re.compile(r"^(\s*(?:[-*+]\s+|\d{1,9}[.)]\s+)?)#")   # "# of rows": Slack has no heading


def _slack_fences(raw):
    """Split each line at a ``` that opens or closes a code block. Give (text, raw line number, kind).

    kind is "text", "code" or "fence". In Slack, a ``` can open a block after text ("Run this: ```") or before
    the first line of code ("```make check"). A ``` at the end of a line of code closes the block ("make check```").
    Two ``` on one line of text hold inline code, so a ``` opens a block only when a line of text has an odd number.
    """
    in_code = False
    for n, line in enumerate(raw.split("\n"), 1):
        rest = line
        while True:
            kind = "code" if in_code else "text"
            marks = [m.start() for m in re.finditer(FENCE, rest)]
            if not (marks if in_code else len(marks) % 2):
                yield rest, n, kind
                break
            at = marks[0] if in_code else marks[-1]
            if rest[:at].strip():
                yield rest[:at], n, kind
            yield FENCE, n, "fence"
            in_code, rest = not in_code, rest[at + len(FENCE):]
            if not rest.strip():
                break


def _slack_indent(line):
    """At most 3 spaces of indent. Slack has no indented code block, but Markdown reads 4 spaces as one."""
    body = line.lstrip(" \t")
    return " " * min(len(line[:len(line) - len(body)].expandtabs(4)), 3) + body


def _slack_links(line):
    """<url|text> to [text](url). This runs on the whole line, because the text of a link can be a code span."""
    code = [m.span() for m in CODE_SPAN.finditer(line)]
    in_code = lambda m: any(a <= m.start() < b for a, b in code)
    return SLACK_LINK.sub(lambda m: m.group(0) if in_code(m) else f"[{m.group(2)}]({m.group(1)})", line)


def slack(raw):
    """Slack mrkdwn: *bold*, _italic_, ~strike~, `code`, ``` code blocks, a line that starts with a bullet character,
    <url|text>, <@user>, and >>> for a quotation to the end. Slack has no heading and no indented code block."""
    def inline(part):
        part = SLACK_MENTION.sub("Mention", part)     # a name, so it can start a sentence
        part = SLACK_STRIKE.sub(r"\1", part)          # the parse has no strikethrough, and the tilde rule reads "~3" as "about 3"
        return INNER_STAR.sub(r"\\*", STAR_BOLD.sub(r"**\1**", part))

    lines, quote_rest = [], False
    for text, n, kind in _slack_fences(raw):
        if kind == "text":
            if text.startswith(">>>"):          # the rest of the message is a quotation
                quote_rest, text = True, text[3:]
            text = LEADING_HASH.sub(r"\1\\#", _slack_indent(BULLET_CHAR.sub(r"\1- ", text)))
            text = _outside_code(_slack_links(text), inline)
            if quote_rest:
                text = "> " + text
        lines.append((text, n))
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
