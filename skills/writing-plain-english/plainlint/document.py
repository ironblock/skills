"""Read Markdown into blocks of sentences, with the text that stays as written set aside.

A code span, a URL or a quotation becomes a holder such as ⟦3⟧. A holder counts as one word
(ASD-STE100 rules 8.5 to 8.7 count code, quoted text and a bracket aside as one word each),
and no rule reads inside it. A holder mark that is in the text itself is held as text.
Block quotes and code blocks are not read at all. In HTML, the tags, the comments and the code
are not read, but the text between them is.

A paragraph can hold more than one block. A title line at its start, such as "**What happened**" or "RUN METADATA",
is a heading. A line that starts with a bold label, such as "**Status:** open", starts a new block when the line before
it has no end mark. After a full stop, the label line stays in the paragraph, and the paragraph keeps all its sentences.

The text can be in another markup format: formats.py turns it into Markdown first.
"""
import html
import re
from dataclasses import dataclass, field
from urllib.parse import unquote

from markdown_it import MarkdownIt

from . import formats

HOLDER = re.compile("⟦(\\d+)⟧")
QUOTATION = re.compile('"[^"\x00\x06]{1,400}"|“[^”\x00\x06]{1,400}”')    # a quotation can wrap over a line break, but not over the end of a block
ASIDE = re.compile(r"(?<!\w)\([^()]{1,400}\)")   # not a suffix such as "worker(s)"
FRONTMATTER = re.compile(r"\A---[ \t]*\n[\w-]+[ \t]*:.*?\n---[ \t]*(?:\n|\Z)", re.S)   # its first line is a YAML key
# The end of a sentence: an end mark, or a quotation that ends with one. A footnote mark can follow it.
SENTENCE_END = re.compile(r"(?:[.!?…][\"”’')\]]*|⟦(\d+)⟧)(?:\[\^[^\]\s]+\])?\s+")
EMOJI_CODE = re.compile(r":[a-z0-9_+-]+:")   # :white_check_mark:
EMOJI = "[\u2190-\u21ff\u2300-\u23ff\u2460-\u27bf\u2b00-\u2bff\U0001f000-\U0001faff\ufe0f\u200d]"
# The marks and emoji that can come before the first word of a sentence.
SENTENCE_LEAD = re.compile("(?:[\"“‘'(\\[\\s]|" + EMOJI_CODE.pattern + "|" + EMOJI + ")*")
# The text that can come around a bold label on a line of its own: "🚨 *Impact*" and "*Status*:" are labels too.
LABEL_MARKS = re.compile("(?:[\\s:]|" + EMOJI_CODE.pattern + "|" + EMOJI + ")+")
# The emoji at the start or the end of such a label. The heading keeps only the words, as "*Impact:*" has them.
LABEL_EMOJI = re.compile("^(?:\\s|" + EMOJI_CODE.pattern + "|" + EMOJI + ")+|(?:\\s|" + EMOJI_CODE.pattern + "|" + EMOJI + ")+$")
SENTENCE_START = re.compile(r"[#@$⟦]|[-−]?\d|[a-z]+[A-Z]")   # or a capital letter: #4512, @dana, $5, -1, macOS
QUOTE_END = re.compile(r"[.!?…][\"”]$")
ABBREVIATION = re.compile(r"(?<![\w.])(?:[A-Za-z]\.){2,}$|\b(?:vs|cf|approx|Fig|Sec|Dr|Mr|Ms)\.$")   # "U.S.", "e.g."
MARKER = re.compile(r"\W*(?:\d+|[A-Za-z])\.")   # a sentence that is only a marker, such as "3."
# An abbreviation is short, so the check searches only this many characters before a full stop. A search of the whole
# sentence so far takes time in proportion to the square of the length of a paragraph whose full stops do not end
# sentences. Only a run of more than 25 initials, as in "A.B.C.", is longer than this.
ABBREVIATION_REACH = 50
BEFORE_NUMBER = re.compile(r"\b(?:No|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept?|Oct|Nov|Dec)\.$")   # "No. 5", "Dec. 15"
NUMBER = re.compile(r"(?:(?<![^\s(\[])[-−])?(?:(?<![\w.])|(?<=(?<![\w.])[vVpP]))\d+(?:[.,:]\d+)*")   # -3, v3.2.1, p99
# A URL ends before the punctuation after it, and it keeps a pair of brackets: /wiki/Disk_quota_(computing).
URL = re.compile("https?://(?:\x02[*_]{1,3}\x03|\\([^\\s()<>\"\x00-\x05]*\\)|[^\\s()<>\"'\\[\\]⟦⟧“”‘’—–\x00-\x05])+"
                 "(?<![.,:;!?\x03])")
EMPHASIS = re.compile("\x02([*_]{1,3})\x03")   # the marks of an emphasis: a bare URL can hold them, as in __init__.py
LINK_OPEN, LINK_CLOSE, BREAK = "\x04", "\x05", "\x00"
TITLE_BREAK = "\x06"   # the end of a title line: the text before it is a heading, and a new block starts after it
LINE_END = re.compile("[.!?…][\"”’')\\]]*\\s*$")   # an end mark at the end of a line, with the quotation marks or brackets after it
TASK = re.compile(r"\A\[[ xX]\][ \t]+")
PHRASE_WORDS = 25   # a bold line with more words than a sentence may have, or with two sentences, is not a heading: the length rules read it
# A title line is the first line of a block: one bold or italic phrase, or a line in capital letters ("RUN METADATA").
# It has at most 8 words and no mark at its end. A short line of plain prose is not a title: it can wrap before a name.
TITLE_WORDS = 8
TITLE_END = re.compile(r"[\w)\]\"”’'⟧]$")   # a word, a closing bracket or quotation mark, or a holder
GOES_ON = {"a", "an", "the", "and", "or", "but", "of", "to", "in", "on", "at", "by", "for", "from", "with", "as", "is", "are",
           "was", "were", "be", "that", "which", "who", "if", "when", "until", "than", "into", "not", "no"}
HREF = re.compile(r"""\bhref\s*=\s*["']([^"']*)["']""", re.I)
HTML_CODE = re.compile(r"<(code|kbd|samp|tt)\b[^>]*>", re.I)
HTML_SKIP = re.compile(r"<!--.*?-->|<(pre|script|style|textarea|blockquote|code|kbd|samp|tt)\b[^>]*>(.*?)</\1\s*>",
                       re.S | re.I)
HTML_TAG = re.compile(r"</?[A-Za-z][^>]*>")
HTML_BLOCK_TAG = re.compile(r"</?(?:address|article|aside|blockquote|br|dd|details|div|dl|dt|figcaption|figure|footer"
                            r"|h[1-6]|header|hr|li|main|nav|ol|p|section|summary|table|tbody|td|tfoot|th|thead|tr|ul)\b", re.I)
# The parser stops at this depth of lists and quotes. It drops the text from there to the end of the text, or to the end
# of the block quote that holds the list. Each level of a list takes two, so a list of up to 49 levels is read.
# The "commonmark" settings of markdown-it have 20, which reads only 9 levels. Its "default" settings have 100.
MAX_NESTING = 100
LIST_MARKS = re.compile(r"^\s*(?:(?:[-+*]|\d{1,9}[.)])(?:\s+|$))+")   # the marks at the start of a list item


@dataclass
class Sentence:
    text: str            # with holders
    line: int
    held: list           # what each holder stands for: (kind, original)

    def resolve(self, text, plain=False):
        """The text with each holder replaced by what it stands for. With plain, code and URLs become \u2423."""
        def one(m, inner=False):
            n = int(m.group(1))
            if n >= len(self.held):
                return m.group(0)
            kind, original = self.held[n]
            if kind == "quote" and not inner:     # a quotation can hold code
                return HOLDER.sub(lambda k: one(k, True), original)
            return "\u2423" if plain and kind != "text" else original
        return HOLDER.sub(one, text)

    def shown(self, text=None):
        return self.resolve(self.text if text is None else text)

    def kind_of(self, holder_match):
        n = int(holder_match.group(1))
        return self.held[n][0] if n < len(self.held) else "text"

    def words(self):
        """The word count: a holder, a bracket aside and a hyphenated group count as one word each.
        An em dash with no spaces is between two words."""
        flat = ASIDE.sub(" ⟦0⟧ ", self.text)
        return sum(1 for w in re.split(r"[\s—]+", flat) if HOLDER.search(w) or re.search(r"\w", w))


@dataclass
class Block:
    kind: str            # "paragraph", "item", "heading" or "cell"
    line: int
    sentences: list
    bold_line: bool = False  # a paragraph that is one bold phrase: it works as a heading

    def text(self):
        return " ".join(s.shown() for s in self.sentences)


@dataclass
class Document:
    blocks: list = field(default_factory=list)
    code: list = field(default_factory=list)      # code spans and code blocks, as written
    links: list = field(default_factory=list)     # link targets and bare URLs
    raw: str = ""
    unread: list = field(default_factory=list)    # (first line, last line) of each part that is nested too deep to read

    def sentences(self, *kinds):
        return [(b, s) for b in self.blocks if not kinds or b.kind in kinds for s in b.sentences]

    def prose(self):
        """The prose in one string, with code as holders and quotations as written."""
        return "\n".join(s.resolve(s.text, plain=True) for _, s in self.sentences())


def _holder(held):
    def hold(kind, original, lines=0):
        held.append((kind, original))
        return f"⟦{len(held) - 1}⟧" + "\n" * lines   # the line breaks that it holds keep the line count of the text
    return hold


def _span_lines(src, at, c):
    """(the line breaks in the source of the code span c, the place after it). src is the source of the inline."""
    body = "".join("[ \n]" if ch == " " else re.escape(ch) for ch in c.content)   # markdown-it makes each line break a space
    m = re.compile(f"{re.escape(c.markup)}[ \n]?{body}[ \n]?{re.escape(c.markup)}").search(src, at)
    return (m.group(0).count("\n"), m.end()) if m else (0, at)


def _hold_spans(src, hold, doc):
    """Hold the bare URLs and the quotations of a flattened text. A URL that is the text of a link is not a second link."""
    def url(m, in_link):
        found = EMPHASIS.sub(r"\1", m.group(0))
        if not in_link:
            doc.links.append(unquote(found))
        return hold("url", found)
    parts = re.split(f"({LINK_OPEN}[^{LINK_CLOSE}]*{LINK_CLOSE}?)", src)   # the text of a link is in a part of its own
    text = "".join(URL.sub(lambda m, p=p: url(m, p.startswith(LINK_OPEN)), p) for p in parts)
    text = EMPHASIS.sub("", text).replace(LINK_OPEN, "").replace(LINK_CLOSE, "")
    return QUOTATION.sub(lambda m: hold("quote", m.group(0).replace("\n", " "), m.group(0).count("\n")), text)


def _ended(parts):
    """True when the last line of the flattened parts ends with an end mark, as a sentence does."""
    line = "".join(parts).rsplit("\n", 1)[-1]
    return bool(LINE_END.search(EMPHASIS.sub("", line).replace(LINK_OPEN, "").replace(LINK_CLOSE, "")))


def _starts_label(children, i):
    """True when the inline children from i on start with a bold label, such as "**Status:**" or "**Owner**:".

    A line that starts with a bold label is a field of a list, such as "**Status:** open". After a line with no end mark,
    it starts a new block. After a full stop, it stays in the paragraph, because Markdown shows the two lines as one paragraph.
    """
    while i < len(children) and children[i].type == "text" and not children[i].content.strip():
        i += 1
    if i >= len(children) or children[i].type != "strong_open":
        return False
    label = ""
    for j in range(i + 1, len(children)):
        c = children[j]
        if c.type == "strong_close":
            after = children[j + 1].content if j + 1 < len(children) and children[j + 1].type == "text" else ""
            return bool(label.strip()) and (label.rstrip().endswith(":") or after.startswith(":"))
        if c.type != "text":
            return False   # code, a link or a line break in the bold text: not a label
        label += c.content
    return False


def _emphasis_title(children, i):
    """True when the line break at i ends a title line that is one bold or italic phrase, such as "**What happened**",
    and the next line starts a sentence. Only the first line of a block can be a title."""
    kids = [c for c in children[:i] if not (c.type == "text" and not c.content.strip())]
    close = {"strong_open": "strong_close", "em_open": "em_close"}
    if len(kids) < 3 or kids[0].type not in close or kids[-1].type != close[kids[0].type] \
            or any(c.type != "text" for c in kids[1:-1]) or not _title("".join(c.content for c in kids[1:-1])):
        return False
    after = next((c for c in children[i + 1:] if c.type not in ("text", "strong_open", "em_open", "link_open") or c.content.strip()),
                 None)   # the first text or code of the next line, in bold or in a link too
    return after is not None and (after.type == "code_inline" or (after.type == "text" and _starts_sentence(after.content, 0)))


def _flatten(inline, doc):
    """One inline token to (text with holders, held). A BREAK or a TITLE_BREAK in the text is the end of a block."""
    held = []
    hold = _holder(held)
    children = inline.children or []
    parts, at, code, breaks = [], 0, None, 0   # code: [tag, opening tag, parts, line breaks] in <code> … </code>
    for i, c in enumerate(children):
        if code:
            if c.type == "html_inline" and re.fullmatch(rf"</{code[0]}\s*>", c.content, re.I):
                doc.code.append("".join(code[2]))
                parts.append(hold("code", code[1] + "".join(code[2]) + c.content, code[3]))
                code = None
            elif c.type in ("softbreak", "hardbreak"):
                code[2].append(" ")
                code[3] += 1
            else:
                code[2].append(c.markup + c.content + c.markup if c.type == "code_inline" else c.content or c.markup)
            continue
        if c.type == "text":
            parts.append(HOLDER.sub(lambda m: hold("text", m.group(0)), c.content))
        elif c.type == "code_inline":
            lines, at = _span_lines(inline.content, at, c)
            doc.code.append(c.content)
            parts.append(hold("code", f"`{c.content}`", lines))
        elif c.type in ("softbreak", "hardbreak"):
            parts.append("\n" + (TITLE_BREAK if not breaks and _emphasis_title(children, i)
                                 else BREAK if _starts_label(children, i + 1) and not _ended(parts) else ""))
            breaks += 1
        elif c.type == "image":
            alt = c.content or "image"
            parts.append(hold("image", " ".join(alt.split()), alt.count("\n")))
        elif c.type == "html_inline":
            doc.links += [unquote(html.unescape(h)) for h in HREF.findall(c.content)]
            if tag := HTML_CODE.fullmatch(c.content):
                code = [tag.group(1), c.content, [], 0]
            else:   # a tag is not text, but <br> is a space between two words
                parts.append((" " if re.match(r"<br\b", c.content, re.I) else "") + "\n" * c.content.count("\n"))
        elif c.type == "link_open":
            doc.links.append(unquote(c.attrGet("href") or ""))
            parts.append(LINK_OPEN)
        elif c.type == "link_close":
            parts.append(LINK_CLOSE)
        elif c.type in ("em_open", "em_close", "strong_open", "strong_close"):
            parts.append(f"\x02{c.markup}\x03")
    if code:
        doc.code.append("".join(code[2]))
        parts.append(hold("code", code[1] + "".join(code[2]), code[3]))
    return _hold_spans("".join(parts), hold, doc), held


def _runs(text):
    """(line, text) for each run of text between two block tags or blank lines."""
    out, run = [], []

    def close():
        if any(p.strip() for _, p in run):
            out.append((run[0][0], "\n".join(p for _, p in run)))
        run.clear()
    for i, line in enumerate(text.split("\n")):
        if not line.strip():
            close()
            continue
        for j, piece in enumerate(line.split(BREAK)):
            if j:
                close()
            run.append((i, piece))
    close()
    return out


def _html(content, doc):
    """(line in the block, text with holders, held) for each run of text in an HTML block."""
    held = []
    hold = _holder(held)
    doc.links += [unquote(html.unescape(h)) for h in HREF.findall(content)]

    def skip(m):
        tag, lines = (m.group(1) or "").lower(), m.group(0).count("\n")
        if tag in ("code", "kbd", "samp", "tt"):
            doc.code.append(html.unescape(m.group(2)))
            return hold("code", " ".join(m.group(0).split()), lines)
        if tag == "pre":
            doc.code.append(html.unescape(m.group(2)).strip())
        return (BREAK if tag else "") + "\n" * lines   # a comment is not text; a block of code or a block quote ends a run

    def code(m):
        doc.code.append(m.group(0)[1:-1])
        return hold("code", m.group(0))
    text = HTML_SKIP.sub(skip, HOLDER.sub(lambda m: hold("text", m.group(0)), content))
    text = re.sub(r"`[^`\n]+`", code, text)
    text = HTML_TAG.sub(lambda m: (BREAK if HTML_BLOCK_TAG.match(m.group(0)) else "") + "\n" * m.group(0).count("\n"), text)
    return [(line, _hold_spans(run, hold, doc), held) for line, run in _runs(html.unescape(text))]


def _starts_sentence(text, at):
    """True when the text at this place starts a sentence."""
    lead = SENTENCE_LEAD.match(text, at)
    rest = text[lead.end():lead.end() + 40]
    quoted = any(q in lead.group(0) for q in "\"“‘'")
    return bool(rest) and (rest[0].isupper() or bool(SENTENCE_START.match(rest)) or (quoted and rest[0].isalpha()))


def _title(line):
    """True when a line has the length and the end of a title."""
    words = line.split()
    return 0 < len(words) <= TITLE_WORDS and bool(TITLE_END.search(line.strip())) and words[-1].lower() not in GOES_ON


def _capitals_title(text):
    """The text with a TITLE_BREAK after its first line when that line is all in capital letters, such as "RUN METADATA".
    A line with fewer than 4 letters, such as "OK" or "AWS", is not a title: it can be the first word of a sentence."""
    first, _, rest = text.partition("\n")
    letters = [ch for ch in HOLDER.sub("", first) if ch.isalpha()]
    if rest.strip() and not rest.startswith((BREAK, TITLE_BREAK)) and _title(first) and len(letters) >= 4 \
            and all(ch.isupper() for ch in letters):
        return first + "\n" + TITLE_BREAK + rest
    return text


def _split(text, held):
    """(start, sentence) for each sentence of a flattened block."""
    cuts, start = [], 0
    for m in SENTENCE_END.finditer(text):
        if not _starts_sentence(text, m.end()):
            continue
        if m.group(1) is not None:   # a holder ends a sentence when it is a quotation that ends with an end mark
            n = int(m.group(1))
            if n >= len(held) or held[n][0] != "quote" or not QUOTE_END.search(held[n][1]):
                continue
        else:
            end = m.start() + 1                                # the text before the end mark, with the mark
            near = max(start, end - ABBREVIATION_REACH)
            if ABBREVIATION.search(text, near, end) or MARKER.fullmatch(text, start, end) \
                    or (BEFORE_NUMBER.search(text, near, end) and text[m.end():m.end() + 1].isdigit()):
                continue
        cuts.append((start, text[start:m.end()]))
        start = m.end()
    cuts.append((start, text[start:]))
    return [(at + len(s) - len(s.lstrip()), s.strip()) for at, s in cuts if s.strip()]


def _label_kids(children):
    """(the types of the inline children with no blank text, True when marks around them are left out).

    The emoji, spaces and colons before or after the rest are left out, so that "🚨 *Impact*" and "*Status*:" on a line
    of their own are one bold phrase, as "*Impact:*" is."""
    kids = [c for c in children if not (c.type == "text" and not c.content.strip())]
    before = len(kids)
    if kids and kids[0].type == "text" and LABEL_MARKS.fullmatch(kids[0].content):
        kids = kids[1:]
    if kids and kids[-1].type == "text" and LABEL_MARKS.fullmatch(kids[-1].content):
        kids = kids[:-1]
    return [c.type for c in kids], len(kids) < before


def _unread_lines(body, span, line_of):
    """(first line, last line) of the text that the parser dropped, or None when it dropped no text, as for an empty
    list item. span is the map of the list item where it stopped."""
    lines = body.split("\n")
    first, last = span[0], max(span[0], min(span[1], len(lines)) - 1)
    while last > first and not lines[last].strip():
        last -= 1
    if not LIST_MARKS.sub("", lines[first]).strip() and first == last:
        return None
    return line_of(first), line_of(last)


def parse(raw, fmt="markdown"):
    raw = raw[1:] if raw.startswith("\ufeff") else raw   # a byte order mark is not text
    doc = Document(raw=raw)
    body = FRONTMATTER.sub(lambda m: "\n" * m.group(0).count("\n"), raw, count=1) if fmt == "markdown" else raw
    body, linemap = formats.FORMATS[fmt](body)
    line_of = (lambda i: linemap[min(i, len(linemap) - 1)]) if linemap else (lambda i: i + 1)
    tokens = MarkdownIt("commonmark", {"maxNesting": MAX_NESTING}).enable(["table", "strikethrough"]).parse(body)
    quote_depth, lists, context = 0, [], "paragraph"
    for i, t in enumerate(tokens):
        if t.type == "list_item_open" and t.level >= MAX_NESTING - 1 and t.map and not quote_depth:
            doc.unread += filter(None, [_unread_lines(body, t.map, line_of)])
        if t.type == "blockquote_open":
            quote_depth += 1
        elif t.type == "blockquote_close":
            quote_depth -= 1
        elif t.type in ("bullet_list_open", "ordered_list_open"):
            lists.append(t.type)
        elif t.type in ("bullet_list_close", "ordered_list_close"):
            lists.pop()
        elif t.type in ("fence", "code_block"):
            if not quote_depth:
                doc.code.append(t.content.strip())
        elif t.type == "heading_open":
            context = "heading"
        elif t.type in ("th_open", "td_open"):
            context = "cell"
        elif t.type == "paragraph_open":
            context = "item" if lists else "paragraph"
        elif t.type == "html_block" and not quote_depth:
            top = t.map[0] if t.map else 0
            for at_line, text, held in _html(t.content, doc):
                sents = [Sentence(s, line_of(top + at_line + text[:at].count("\n")), held) for at, s in _split(text, held)]
                if sents:
                    doc.blocks.append(Block("item" if lists else "paragraph", sents[0].line, sents))
        elif t.type == "inline" and not quote_depth:
            text, held = _flatten(t, doc)
            if context == "item":
                text = TASK.sub("", text)   # a task box, checked or not, is not a word
            if context in ("paragraph", "item"):
                text = _capitals_title(text)
            top = t.map[0] if t.map else 0
            kids, marked = _label_kids(t.children or [])
            # A title line is a heading, and each line that starts with a bold label is a block of its own.
            parts = re.split(f"([{BREAK}{TITLE_BREAK}])", text)
            for piece, end in zip(parts[::2], parts[1::2] + [""]):
                sents = [Sentence(s, line_of(top + piece[:at].count("\n")), held) for at, s in _split(piece, held)]
                bold = len(parts) == 1 and context == "paragraph" and len(kids) >= 3 and kids[0] == "strong_open" \
                    and kids[-1] == "strong_close" and kids.count("strong_open") == 1 and len(sents) == 1 \
                    and sents[0].words() <= PHRASE_WORDS
                if bold and marked:   # "🚨 *Impact*" is the heading "Impact"
                    sents = [Sentence(LABEL_EMOJI.sub("", sents[0].text) or sents[0].text, sents[0].line, held)]
                if sents:   # a line that is one bold phrase, such as "**Impact:**", works as a heading
                    doc.blocks.append(Block("heading" if bold or end == TITLE_BREAK else context, line_of(top), sents, bold_line=bold))
                top += piece.count("\n")
    return doc
