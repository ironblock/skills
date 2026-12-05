"""Read Markdown into blocks of sentences, with the text that stays as written set aside.

A code span or a quotation becomes a holder such as ⟦3⟧. A holder counts as one word
(ASD-STE100 rules 8.5 to 8.7 count code, quoted text and a bracket aside as one word each),
and no rule reads inside it. Block quotes and code blocks are not read at all.

The text can be in another markup format: formats.py turns it into Markdown first.
"""
import re
from dataclasses import dataclass, field

from markdown_it import MarkdownIt

from . import formats

HOLDER = re.compile("⟦(\\d+)⟧")
QUOTATION = re.compile(r'"[^"\n]{1,400}"|“[^”\n]{1,400}”')
ASIDE = re.compile(r"\([^()\n]{1,400}\)")
FRONTMATTER = re.compile(r"\A﻿?---[ \t]*\n.*?\n---[ \t]*(?:\n|\Z)", re.S)
SENTENCE_END = re.compile(r"[.!?][\"”’')\]]*\s+(?=[\"“‘(\[⟦]*[A-Z0-9⟦])")
ABBREVIATION = re.compile(r"\b(?:e\.g|i\.e|etc|vs|cf|approx|Fig|No|Sec|Dr|Mr|Ms)\.$|^\W*(?:\d+|[A-Za-z])\.$")   # or a marker: "3."
NUMBER = re.compile(r"(?<![\w.])\d+(?:[.,:]\d+)*")
URL = re.compile(r"https?://[^\s<>\"')\]]+")


@dataclass
class Sentence:
    text: str            # with holders
    line: int
    held: list           # what each holder stands for: (kind, original)

    def shown(self, text=None):
        return HOLDER.sub(lambda m: self.held[int(m.group(1))][1], self.text if text is None else text)

    def kind_of(self, holder_match):
        return self.held[int(holder_match.group(1))][0]

    def words(self):
        """The word count: a holder, a bracket aside and a hyphenated group count as one word each."""
        flat = ASIDE.sub(" ⟦0⟧ ", self.text)
        return sum(1 for w in flat.split() if HOLDER.search(w) or re.search(r"\w", w))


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

    def sentences(self, *kinds):
        return [(b, s) for b in self.blocks if not kinds or b.kind in kinds for s in b.sentences]

    def prose(self):
        """The prose in one string, with code as holders and quotations as written."""
        out = []
        for b, s in self.sentences():
            out.append(HOLDER.sub(lambda m, s=s: s.held[int(m.group(1))][1] if s.kind_of(m) == "quote" else "\u2423", s.text))
        return "\n".join(out)


def _flatten(inline, doc):
    """One inline token to (text with holders, held)."""
    held, parts = [], []

    def hold(kind, original):
        held.append((kind, original))
        return f"⟦{len(held) - 1}⟧"

    for c in inline.children or []:
        if c.type == "text":
            parts.append(c.content)
        elif c.type == "code_inline":
            doc.code.append(c.content)
            parts.append(hold("code", f"`{c.content}`"))
        elif c.type in ("softbreak", "hardbreak"):
            parts.append("\n")
        elif c.type == "image":
            parts.append(hold("image", c.content or "image"))
        elif c.type == "link_open":
            doc.links.append(c.attrGet("href") or "")
    text = "".join(parts)
    for m in URL.finditer(text):
        doc.links.append(m.group(0))
    text = URL.sub(lambda m: hold("url", m.group(0)), text)
    text = QUOTATION.sub(lambda m: hold("quote", m.group(0)), text)
    return text, held


def _split(text):
    """(start, sentence) for each sentence of a flattened block."""
    out, start = [], 0
    for m in SENTENCE_END.finditer(text):
        end = m.start() + 1
        if ABBREVIATION.search(text[start:end]):
            continue
        out.append((start, text[start:m.end()].strip()))
        start = m.end()
    if text[start:].strip():
        out.append((start, text[start:].strip()))
    return out


def parse(raw, fmt="markdown"):
    doc = Document(raw=raw)
    body = FRONTMATTER.sub(lambda m: "\n" * m.group(0).count("\n"), raw, count=1)
    body, linemap = formats.FORMATS[fmt](body)
    line_of = (lambda i: linemap[min(i, len(linemap) - 1)]) if linemap else (lambda i: i + 1)
    tokens = MarkdownIt("commonmark").enable("table").parse(body)
    quote_depth, lists, context = 0, [], "paragraph"
    for i, t in enumerate(tokens):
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
        elif t.type == "inline" and not quote_depth:
            text, held = _flatten(t, doc)
            top = t.map[0] if t.map else 0
            first = line_of(top)
            sents = [Sentence(s, line_of(top + text[:at].count("\n")), held) for at, s in _split(text)]
            kids = [c.type for c in t.children or [] if not (c.type == "text" and not c.content.strip())]
            bold = context == "paragraph" and len(kids) >= 3 and kids[0] == "strong_open" and kids[-1] == "strong_close" \
                and kids.count("strong_open") == 1
            if sents:   # a line that is one bold phrase, such as "**Impact:**", works as a heading
                doc.blocks.append(Block("heading" if bold else context, first, sents, bold_line=bold))
    return doc
