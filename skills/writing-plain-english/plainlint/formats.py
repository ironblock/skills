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


# A {code} or {noformat} tag, {quote}, or the tag of a panel. A code macro that ends on the same line ("one") stays in
# the text, and so does a tag in {{monospace}}.
JIRA_TAG = re.compile(r"\{\{.+?\}\}|\{(?P<name>code|noformat)(?::[^}]*)?\}(?P<one>.+?\{(?P=name)\})?|\{quote\}"
                      r"|\{(?P<panel>panel|info|note|tip|warning)(?::(?P<params>[^}\n]*))?\}")
# Jira shows each emoticon as an icon. So each one becomes an emoji, which is not a word and has no marks.
JIRA_EMOTICONS = {
    ":)": "🙂", ":(": "🙁", ":P": "😛", ":p": "😛", ":D": "😀", ";)": "😉", "(y)": "👍", "(n)": "👎", "(i)": "🛈",
    "(/)": "✅", "(x)": "❌", "(!)": "⚠", "(+)": "➕", "(-)": "➖", "(?)": "❓", "(on)": "💡", "(off)": "💡",
    "(*)": "⭐", "(*r)": "⭐", "(*g)": "⭐", "(*b)": "⭐", "(*y)": "⭐", "(flag)": "🚩", "(flagoff)": "🏳",
}
# Not after a letter, a digit or a slash, and not before one: "f(x)", "/a/(x)/b" and "10:D" stay as written.
JIRA_EMOTICON = re.compile(r"(?<![\w:;/])(?:" + "|".join(map(re.escape, sorted(JIRA_EMOTICONS, key=len, reverse=True)))
                           + r")(?![\w/])")
# A reader takes (?) or (!) after a word as the end of a sentence, so there it becomes an end mark.
JIRA_END_EMOTICONS = {"(?)": "?", "(!)": "\\!"}    # "\!", so that "(!)[" does not start a Markdown image
# The target of a link, as in [text|https://…], or a bare URL. Jira shows no icon in it.
JIRA_TARGET = re.compile(r"(?<=\[)[^|\]\n]*\|(?P<target>[^\]\s|]+)|https?://[^\s\]|]+")
JIRA_LIST = re.compile(r"^([*#]+|-)\s+(.*)$")
JIRA_INLINE_CODE = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)"           # a Markdown code span, as written
                              r"|\{\{(.+?)\}\}"                                # {{monospace}}
                              r"|\{(code|noformat)(?::[^}]*)?\}(.+?)\{\4\}")   # a code macro on one line
# In a table row: a link, an image, {{code}} or a code macro, which can hold a pipe, or the pipe that ends a cell.
JIRA_CELL = re.compile(r"\{\{.*?\}\}|\[[^\]\n]*\]|![^\s!|]*\.[^\s!|]+(?:\|[^!\n]*)?!"
                       r"|\{(code|noformat)(?::[^}]*)?\}.+?\{\1\}|(?P<bar>\|\|?)")
# A mark at the start of a line that Markdown reads as a block, and that Jira shows as text.
JIRA_MARKDOWN_START = re.compile(r"\d{1,9}(?=[.)](?:\s|$))|>|#{1,6}(?:\s|$)|[-+*](?:\s|$)")


def _jira_span(code):
    """A Markdown code span that holds the code as written: it has more backticks around it than in it."""
    if not code.strip():
        return code
    ticks = "`" * (max(map(len, re.findall("`+", code)), default=0) + 1)
    pad = " " if code.startswith("`") or code.endswith("`") else ""
    return ticks + pad + code + pad + ticks


def _jira_text(line):
    """A line of Jira text as a line of Markdown text: no indent, and a mark at its start escaped."""
    line = line.strip()
    m = JIRA_MARKDOWN_START.match(line)
    if not m:
        return line
    if line[0].isdigit():                    # "1. " starts a list: escape the point
        return line[:m.end()] + "\\" + line[m.end():]
    return "\\" + line


def _jira_emoticons(text, after_word=False):
    """The text with each emoticon as the icon that Jira shows. An emoticon in a link target or a URL stays as written.
    A (?) or (!) after a word on its line becomes an end mark. after_word: a word, such as code, comes before the text."""
    kept = [m.span("target") if m.group("target") else m.span() for m in JIRA_TARGET.finditer(text)]

    def icon(m):
        if any(a <= m.start() < b for a, b in kept):
            return m.group(0)
        lines = text[:m.start()].split("\\\\")          # \\ is a line break
        word = re.search(r"[^\W_]", JIRA_EMOTICON.sub("", lines[-1])) or (after_word and len(lines) == 1)
        return JIRA_END_EMOTICONS[m.group(0)] if word and m.group(0) in JIRA_END_EMOTICONS else JIRA_EMOTICONS[m.group(0)]
    return JIRA_EMOTICON.sub(icon, text)


def _jira_title(params):
    """The title of a panel, from its parameters: "title=Root cause|borderStyle=dashed" gives "Root cause"."""
    for param in (params or "").split("|"):
        key, _, value = param.partition("=")
        if key.strip().lower() == "title" and value.strip():
            return value.strip()
    return ""


def _jira_cells(row):
    """The cells of a table row that has no pipe at its start or end.

    A pipe in a link, an image or code does not end a cell.
    """
    cells, start = [], 0
    for m in JIRA_CELL.finditer(row):
        if m.group("bar"):
            cells.append(row[start:m.start()].strip())
            start = m.end()
    return cells + [row[start:].strip()]


def _jira_blocks(lines):
    """Put a blank line between two lines of text, because in Jira a line break ends a line.

    lines is a list of (text, raw line number, group). Two lines with the same group, such as the lines of one
    code block, one table or one quote, stay together. A line with the group None is a block on its own.
    """
    out = []
    for i, (text, n, group) in enumerate(lines):
        out.append((text, n))
        nxt, _, next_group = lines[i + 1] if i + 1 < len(lines) else ("", n, None)
        if text.strip() and nxt.strip() and (group is None or group != next_group):
            out.append(("", n))
    return "\n".join(t for t, _ in out), [n for _, n in out]


def jira(raw):
    """Atlassian wiki markup (Jira, Confluence): h1. to h6., *bold*, ~subscript~, {{code}}, {code} and {noformat}
    blocks, {quote}, bq., lists with *, # and -, [text|url], \\\\ for a line break, and tables with || and |.
    The text in a {panel}, {info}, {note}, {tip} or {warning} box is read, and its title is a heading. {color} and
    {anchor} show no text, and an emoticon such as (/) is an icon. A (?) or (!) after a word ends a sentence."""
    def marks(text, after_word=False):
        text = _jira_emoticons(text, after_word)
        text = re.sub(r"\{color[^}]*\}|\{anchor:[^}\n]*\}", "", text).replace("\\\\", "\n")    # \\ is a line break
        text = re.sub(r"\[~([^\]\n]+)\]", r"@\1", text)
        text = re.sub(r"(?<![~/])~(\w+)~(?!~)", r"\1", text)                  # ~subscript~, as in CO~2~
        text = re.sub(r"\[([^|\]\n]+)\|([^\]\s|]+)(?:\|[^\]\n]*)?\]", r"[\1](\2)", text)
        text = re.sub(r"\[(https?://[^\]\s|]+)\]", r"<\1>", text)
        return STAR_BOLD.sub(r"**\1**", text)

    def inline(text):
        """The text in Markdown, with each line break as a newline. The marks do not change the code."""
        parts, at = [], 0
        for m in JIRA_INLINE_CODE.finditer(text):
            if m.group(1):
                code = m.group(0)
            else:
                code = _jira_span(m.group(3) if m.group(3) is not None else m.group(5).strip())
            parts += [marks(text[at:m.start()], at > 0), code]
            at = m.end()
        return "".join(parts) + marks(text[at:], at > 0)

    out, lists, table = [], [], []       # lists: the Jira depth of each open list item
    code, code_lines, code_start, quote, groups = None, [], 0, False, 0

    def emit(text, n, group=None):
        if quote:                        # each line in a quote, code too, has the quote mark
            text, group = "> " + text, "quote"
        out.append((text, n, group))

    def end_table():
        nonlocal groups
        if not table:
            return
        groups += 1
        width = max(len(cells) for cells, _, _ in table)
        row = lambda cells: "| " + " | ".join(inline(c).replace("\n", " ").replace("|", "\\|") for c in cells) + " |"
        cells, header, n = table[0]
        if header:
            emit(row(cells + [""] * (width - len(cells))), n, groups)
        else:                                    # Markdown needs a header row
            emit("|" + " |" * width, n, groups)
        emit("|" + "---|" * width, n, groups)
        for cells, _, n in table[1 if header else 0:]:
            emit(row(cells), n, groups)
        table.clear()

    def end_code(n):
        nonlocal code, groups
        groups += 1
        fence = "`" * max(3, 1 + max((len(r) for text, _ in code_lines for r in re.findall("`+", text)), default=0))
        emit(fence, code_start, groups)
        for text, k in code_lines:
            emit(text, k, groups)
        emit(fence, n, groups)
        code = None

    def text_line(text, n):
        """A line of text, or the part of a line before or after a block tag."""
        stripped = text.strip()
        if not stripped.startswith("|"):
            end_table()
        m = JIRA_LIST.match(stripped)
        if not m:
            lists.clear()
        if re.fullmatch(r"-{4,}", stripped):
            emit("---", n)
        elif re.match(r"h[1-6]\. ", stripped):
            emit("#" * int(stripped[1]) + " " + inline(stripped[4:]).replace("\n", " "), n)
        elif stripped.startswith("bq. "):
            for part in inline(stripped[4:]).split("\n"):
                emit("> " + part.strip(), n, "quote")
        elif m:
            while lists and lists[-1] >= len(m.group(1)):
                lists.pop()
            lists.append(len(m.group(1)))       # so an item is at most one level deeper than the item before it
            indent, mark = "    " * (len(lists) - 1), "1. " if m.group(1).endswith("#") else "- "
            parts = [p for p in inline(m.group(2)).split("\n") if p.strip()] or [""]
            emit(indent + mark + _jira_text(parts[0]), n)
            for part in parts[1:]:              # after a line break: a new paragraph in the item
                emit(indent + " " * len(mark) + _jira_text(part), n)
        elif stripped.startswith("|"):
            table.append((_jira_cells(stripped.strip("|")), stripped.startswith("||"), n))
        else:
            for part in [p for p in inline(stripped).split("\n") if p.strip()] or [""]:
                emit(_jira_text(part), n)

    n = 0
    for n, line in enumerate(raw.split("\n"), 1):
        rest = line
        while True:
            if code:
                m = re.search(r"\{" + code + r"\}", rest)    # a code block ends only at its own tag, with no parameters
                if not m:
                    code_lines.append((rest, n))
                    break
                if rest[:m.start()].strip():
                    code_lines.append((rest[:m.start()], n))
                end_code(n)
            else:
                m = next((t for t in JIRA_TAG.finditer(rest) if t.group(0) == "{quote}" or t.group("panel")
                          or (t.group("name") and not t.group("one"))), None)
                if not m or rest[:m.start()].strip():
                    text_line(rest[:m.start()] if m else rest, n)
                if not m:
                    break
                end_table()
                lists.clear()
                if m.group("name"):
                    code, code_lines, code_start = m.group("name"), [], n
                elif m.group("panel"):
                    title = _jira_title(m.group("params"))
                    if title:
                        emit("###### " + inline(title).replace("\n", " "), n)
                else:
                    quote = not quote
            rest = rest[m.end():]           # the text after a tag is read like a line of its own
            if not rest.strip():
                break
    if code:
        end_code(n)
    end_table()
    return _jira_blocks(out)


FORMATS = {"markdown": markdown, "slack": slack, "jira": jira}
