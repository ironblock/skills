"""The checks on a rewrite against its source.

A pattern can tell that a code span, a number or a link of the source is not in the rewrite, so those
are "fix" findings. A pattern can only count hedges, conditions and link words, so a changed count is a
"check" finding. An equal count does not prove an equal claim: a judge has to read both texts for that.
"""
import collections
import re

from . import words
from .document import NUMBER
from .rules import Finding

LONGER = 1.4        # a rewrite with more than 1.4 times the words of its source gets a finding
HEADING_WORDS = 6   # a longer heading is a title or a sentence, and a rewrite may reword those


def _squash(s):
    return " ".join(s.split())


def _key(s):
    return " ".join(re.findall(r"[a-z0-9]+", s.lower()))


def _counts(doc):
    prose = doc.prose().lower().replace("’", "'")
    out = {}
    for cls, entries in words.CLASSES.items():
        out[cls] = collections.Counter()
        for e in entries:
            pat = r"(?<=[a-z])n't(?![\w'])" if e == "n't" else r"(?<![\w'])" + r"\s+".join(map(re.escape, e.split())) + r"(?![\w'])"
            n = len(re.findall(pat, prose))
            if n:
                out[cls][e] = n
    return out


def _lost(old_items, new_items):
    return list((collections.Counter(old_items) - collections.Counter(new_items)).elements())


def check(old, new):
    out = []
    for code in _lost(map(_squash, old.code), map(_squash, new.code)):
        shown = code if len(code) <= 60 else code[:57] + "…"
        where = "It is in the rewrite with no backticks: add them." if code in _squash(new.raw) else "Put it back."
        out.append(Finding("fix", 0, "missing-code", f"`{shown}` is in the source and not in the rewrite. {where}"))
    for n in _lost(NUMBER.findall(old.prose()), NUMBER.findall(new.prose())):
        out.append(Finding("fix", 0, "missing-number", f'"{n}" is in the source and not in the rewrite. Put it back on its claim.'))
    for url in _lost((u.rstrip("/.,") for u in old.links if u), (u.rstrip("/.,") for u in new.links if u)):
        out.append(Finding("fix", 0, "missing-link", f"<{url}> is in the source and not in the rewrite. Put it back."))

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

    source = _key(old.raw)
    for block in new.blocks:
        if block.kind == "heading" or block.bold_line:
            name = _key(re.sub(r"^\s*\d+[.)]\s*", "", block.text()))
            if name and len(name.split()) <= HEADING_WORDS and name not in source:
                out.append(Finding("check", block.line, "new-heading",
                                   f'"{block.text().strip("*: ")}" is not in the source. Check that the source has the content under it.'))

    wa, wb = len(old.raw.split()), len(new.raw.split())
    if wa and wb / wa > LONGER:
        out.append(Finding("check", 0, "longer", f"{wb} words, and the source has {wa} ({wb / wa:.0%}). Look for a claim that is stated twice."))
    return out
