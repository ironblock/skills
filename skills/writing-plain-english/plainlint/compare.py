"""The checks on a rewrite against its source.

A pattern can tell that a code span, a number or a link of the source is not in the rewrite, so those
are "fix" findings. A code span that the rewrite has only in text that the check does not read, such as a
block quote, is a "check" finding. A pattern can only count hedges, conditions and link words, so a changed
count is a "check" finding. An equal count does not prove an equal claim: a judge has to read both texts for that.
"""
import collections
import re

from . import rules, words
from .document import HOLDER, NUMBER
from .rules import LATIN, Finding

LONGER = 1.4        # a rewrite with more than 1.4 times the words of its source gets a finding
HEADING_WORDS = 6   # a longer heading is a title or a sentence, and a rewrite may reword those
EMOJI = re.compile(r"(?<![\w:])(?::[a-z0-9_+'-]+:)+(?![\w:])")   # ":+1:" and ":100:" are emoji, not numbers
MONTH = re.compile(r"\bMay\b")
# The fix for "etc." is to name the items, and only the source can give them. The fix for "e.g." or "i.e." only changes
# the words, so it stays a fix when the source has them too.
NEEDS_SOURCE = ("etc",)
LATIN_SAID = re.compile(r'\A"([^"]+)"')   # the abbreviation, as a "latin" finding shows it


def _squash(s):
    """The text on one line, as a finding shows it."""
    return " ".join(s.split())


def _key(s):
    return " ".join(re.findall(r"[a-z0-9]+", s.lower()))


def _has(text, piece):
    """True when piece is in text, and not as a part of a longer word: "timeout" is not in "read_timeout"."""
    return re.search(r"(?<!\w)" + re.escape(piece) + r"(?!\w)", text) is not None


def _sentences(doc):
    """The prose of each sentence, as Document.prose() gives it: quotations as written, other held text as one mark."""
    for _, s in doc.sentences():
        yield _squash(HOLDER.sub(lambda m, s=s: s.shown(m.group(0)) if s.kind_of(m) == "quote" else "␣", s.text))


def _no_month(sentence):
    """Take out "May" the month, so that only "may" the hedge is counted.

    "May" is the hedge only when it starts the sentence and no number follows it: "May 5" is a date.
    """
    def month(m):
        first = not re.search(r"[^\W_]", sentence[:m.start()])
        return m.group(0) if first and not re.match(r",?\s*\d", sentence[m.end():]) else "␣"
    return MONTH.sub(month, sentence)


def _counts(doc):
    prose = "\n".join(map(_no_month, _sentences(doc))).lower().replace("’", "'")
    # The check tells the writer to take the "not" out of "Isn't the job running?", so that "n't" is not a claim to keep.
    dropped = sum(rules.dropped_negations(s.text) for _, s in doc.sentences())
    out = {}
    for cls, entries in words.CLASSES.items():
        out[cls] = collections.Counter()
        for e in entries:
            pat = r"(?<=[a-z])n't(?![\w'])" if e == "n't" else r"(?<![\w'])" + r"\s+".join(map(re.escape, e.split())) + r"(?![\w'])"
            n = len(re.findall(pat, prose)) - (dropped if e == "n't" else 0)
            if n > 0:
                out[cls][e] = n
    return out


def _numbers(doc, code=()):
    """The numbers of the prose, and of the code that is given. An emoji such as ":+1:" has no number."""
    return NUMBER.findall(EMOJI.sub(" ", doc.prose())) + [n for c in code for n in NUMBER.findall(c)]


def _number_key(n):
    return re.sub(r"^0+(?=\d)", "", n)   # "03" in "2026-03-04" is the 3 of "3/4"


def _lost(old_items, new_items, key=None):
    """The items of old that new does not have, as many times as old has more of them.

    With a key, two items with the same key are the same item, and a lost item is shown as old has it.
    """
    key, old_items = key or (lambda x: x), list(old_items)
    shown = {}
    for item in old_items:
        shown.setdefault(key(item), item)
    return [shown[k] for k in (collections.Counter(map(key, old_items)) - collections.Counter(map(key, new_items))).elements()]


def _unread(doc):
    """The raw text with the code and the link targets of the document taken out.

    A piece of this text that is not in the prose is in text that the check does not read, such as a block quote.
    """
    text = _squash(doc.raw)
    for piece in sorted({_squash(c) for c in doc.code} | set(doc.links), key=len, reverse=True):
        if piece:
            text = re.sub(r"(?<!\w)" + re.escape(piece) + r"(?!\w)", " ", text)
    return text


def _missing_code(old, new):
    old_code, new_code = collections.Counter(map(_squash, old.code)), collections.Counter(map(_squash, new.code))
    prose, unread = _squash(new.prose()), _unread(new)
    out = []
    for code, lost in (old_code - new_code).items():
        shown = code if len(code) <= 60 else code[:57] + "…"
        kept = new_code[code]
        if kept:
            where = "The rewrite also has it with no backticks: add them." if _has(prose, code) else "Put it back on its claim."
            out.append(Finding("fix", 0, "missing-code", f"`{shown}` is in backticks {old_code[code]} times in the source "
                                                         f"and {kept} {'time' if kept == 1 else 'times'} in the rewrite. {where}"))
        elif _has(prose, code):
            out += [Finding("fix", 0, "missing-code", f"`{shown}` is in the source and not in the rewrite. "
                                                      "It is in the rewrite with no backticks: add them.") for _ in range(lost)]
        elif _has(unread, code):
            out += [Finding("check", 0, "missing-code", f"`{shown}` is in the source. In the rewrite, it is only in text that the "
                                                        "check does not read, such as a block quote. Check that its claim still has it.")
                    for _ in range(lost)]
        else:
            out += [Finding("fix", 0, "missing-code", f"`{shown}` is in the source and not in the rewrite. Put it back.")
                    for _ in range(lost)]
    return out


def _words(raw):
    """The number of words: a list mark, a table rule or another mark with no letter or digit is not a word."""
    return sum(1 for w in raw.split() if re.search(r"[^\W_]", w))


def _latin_key(said):
    return said.lower().replace(".", "")   # "etc." and "etc" are the same abbreviation


def kept_latin(old, new):
    """The findings of the rules on the rewrite new, with a "latin" fix made a hint when the source has the same "etc.".

    The source may not name the items. Then the writer cannot name them, and must keep "etc.".
    The source gives this hint as many times as it has the abbreviation. Each other one stays a fix.
    Each "etc." of the rewrite is counted, also when a line has two. Only then are the same findings on a line made one.
    """
    left = collections.Counter(_latin_key(m.group(0)) for _, s in old.sentences() for m in LATIN.finditer(s.text))
    out = []
    for f in rules.each(new):
        said = LATIN_SAID.match(f.text) if f.rule == "latin" and f.level == "fix" else None
        key = _latin_key(said.group(1)) if said else ""
        if key in NEEDS_SOURCE and left[key] > 0:
            left[key] -= 1
            f = Finding("check", f.line, f.rule, f'"{said.group(1)}": the source has it too. If the source names the other items, '
                                                 f'write them. If not, keep "{said.group(1)}", and name it in your reply.')
        out.append(f)
    return rules.unique(out)


def check(old, new):
    out = _missing_code(old, new)
    for n in _lost(_numbers(old), _numbers(new, new.code), key=_number_key):
        out.append(Finding("fix", 0, "missing-number", f'"{n}" is in the source and not in the rewrite. Put it back on its claim.'))
    for url in _lost((u.rstrip("/.,") for u in old.links if u), (u.rstrip("/.,") for u in new.links if u)):
        out.append(Finding("fix", 0, "missing-link", f"<{_squash(url)}> is in the source and not in the rewrite. Put it back."))

    a, b = _counts(old), _counts(new)
    for cls in words.CLASSES:
        na, nb = sum(a[cls].values()), sum(b[cls].values())
        if cls == "link words":
            if nb > na:
                more = ", ".join(f'"{e}" {a[cls][e]}→{b[cls][e]}' for e in b[cls] if b[cls][e] > a[cls][e])
                out.append(Finding("check", 0, "more-link-words",
                                   f"{na} in the source and {nb} in the rewrite ({more}). A link word that the source does not have is a new claim."))
        elif nb < na:
            fewer = ", ".join(f'"{e}" {a[cls][e]}→{b[cls][e]}' for e in a[cls] if b[cls][e] < a[cls][e])
            out.append(Finding("check", 0, "fewer-" + cls.replace(" ", "-"),
                               f"{na} in the source and {nb} in the rewrite ({fewer}). Find each one in the source and check that its claim still has it."))

    # The source as written, and as the check read it: a format changes some marks, such as "<@U123>" to "@mention".
    source = " | ".join([_key(old.raw)] + [_key(blk.text()) for blk in old.blocks])
    for block in new.blocks:
        if block.kind == "heading" or block.bold_line:
            name = _key(re.sub(r"^\s*\d+[.)]\s*", "", block.text()))
            if name and len(name.split()) <= HEADING_WORDS and f" {name} " not in f" {source} ":
                out.append(Finding("check", block.line, "new-heading",
                                   f'"{_squash(block.text()).strip("*: ")}" is not in the source. Check that the source has the content under it.'))

    wa, wb = _words(old.raw), _words(new.raw)
    if wa and wb / wa > LONGER:
        out.append(Finding("check", 0, "longer", f"{wb} words, and the source has {wa} ({wb / wa:.0%}). Look for a claim that is stated twice."))
    return out
