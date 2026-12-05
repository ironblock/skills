"""The checks on one text.

A "fix" finding comes from a rule that a pattern decides: the pattern is in the text, or it is not.
A "check" finding is a hint from a pattern that is right most of the time. A person or a model decides.
Each finding names its fix, so the reader of a finding does not have to recall the rule.
"""
import re
from dataclasses import dataclass

from . import words
from .document import ASIDE, HOLDER

MAX_WORDS, MAX_SENTENCES = 25, 4   # a step has at most 20 words, but a pattern cannot tell which sentence is a step


@dataclass
class Finding:
    level: str   # "fix" or "check"
    line: int
    rule: str
    text: str


def _alt(entries):
    return "|".join(re.escape(e) for e in sorted(entries, key=len, reverse=True))


ARROW = re.compile(r"→|⇒|(?<![-<=!])[-=]>")
CONTRACTION = re.compile(r"\b[A-Za-z]+(?:n['’]t|['’](?:re|ve|ll|d|m))\b|\b(?:it|that|there|here|what|let)['’]s\b", re.I)
LATIN = re.compile(r"(?<![\w.])(?:e\.g\.|i\.e\.|etc\.|cf\.|viz\.|vs\.?)(?!\w)", re.I)
TILDE = re.compile(r"~\s?(\d[\w.,:]*)")
PER = re.compile(r"\b(?:as )?per(?:-(\w+)|\s+(\w+))", re.I)
CODE_POSSESSIVE = re.compile("(⟦\\d+⟧)['’]s\\b")
PRONOUN_START = re.compile(
    r"^(?:So |But |And |Then )?(It|This|That|These|Those|They) (is|was|are|were|has|have|had|will|can|could|may|might|must"
    r"|should|does|did|means|shows|makes|gives|needs|keeps|holds|lets|happens|works|fails|causes|leaves|adds|removes|changes)\b")
DUMMY_IT = re.compile(r"^It (?:is|was) (?:not )?(?:known|possible|likely|unlikely|unclear|clear|true|important|necessary"
                      r"|safe|easy|hard|time|better|enough)\b")
ING_CLAUSE = re.compile(r",\s+(?!including\b|according\b|following\b|using\b|depending\b|assuming\b|starting\b|during\b"
                        r"|nothing\b|anything\b|something\b|everything\b)([a-z]+ing)\b")
SESSION_REF = re.compile(r"\b(?:as (?:discussed|mentioned|noted|described|agreed)|(?:the|see|listed|mentioned|described|noted)"
                         r" (?:\w+ )?(?:above|below|earlier)|the former|the latter|aforementioned)\b", re.I)
PHRASAL = re.compile(r"\b(?:" + _alt(words.PHRASAL) + r")\b", re.I)
IDIOM = re.compile(r"\b(?:" + _alt(words.IDIOMS) + r")s?\b", re.I)


def _expand(c):
    low = c.lower().replace("’", "'")
    if low in words.CONTRACTIONS:
        return words.CONTRACTIONS[low]
    for tail, full in (("n't", " not"), ("'re", " are"), ("'ve", " have"), ("'ll", " will"), ("'d", " would"), ("'m", " am")):
        if low.endswith(tail):
            return c[:-len(tail)] + full
    return None


def _sentence_findings(block, s):
    t, out = s.text, []

    def add(level, rule, text):
        out.append(Finding(level, s.line, rule, text))

    if ";" in t:
        add("fix", "semicolon", f'"{s.shown()[:60]}…": write two sentences.')
    for m in ARROW.finditer(t):
        add("fix", "arrow", f'"{m.group(0)}": write the verb in words ("When the disk is full, the upload stops.").')
    for m in CONTRACTION.finditer(t):
        full = _expand(m.group(0))
        add("fix", "contraction", f'"{m.group(0)}": write "{full}".' if full else f'"{m.group(0)}": write the words in full.')
    for m in LATIN.finditer(t):
        full = words.LATIN.get(m.group(0).lower(), "the words in English")
        add("fix", "latin", f'"{m.group(0)}": write {full if full.startswith("the ") else chr(34) + full + chr(34)}.')
    for m in TILDE.finditer(t):
        add("fix", "tilde", f'"{m.group(0)}": write "about {m.group(1)}".')
    for m in PER.finditer(t):
        nxt = m.group(1) or m.group(2)
        if m.group(2) and not m.group(0).lower().startswith("as ") and nxt.lower().rstrip("s") in words.UNITS:
            continue
        if m.group(1):
            add("fix", "per", f'"{m.group(0)}": write "for each {nxt}", after the noun ("a limit for each job").')
        elif m.group(0).lower().startswith("as ") or nxt.lower() in ("the", "a", "an", "this", "that", "our", "your"):
            add("fix", "per", f'"{m.group(0)}": name the source in words ("as the design note says").')
        else:
            add("fix", "per", f'"{m.group(0)}": write "for each {nxt}". If "per" means "as the {nxt} says", name the source in words.')
    for m in CODE_POSSESSIVE.finditer(t):
        if s.kind_of(HOLDER.match(m.group(1))) == "code":
            code = s.shown(m.group(1))
            add("fix", "code-possessive", f'"{code}\'s": write "the … of {code}".')
    m = PRONOUN_START.match(t)
    if m and not DUMMY_IT.match(t):
        add("check", "pronoun-start", f'"{m.group(1)} {m.group(2)}": if "{m.group(1)}" stands for a thing in the sentence before, '
                                      f'write the noun.')
    for m in ING_CLAUSE.finditer(t):
        add("check", "ing-clause", f'", {m.group(1)}": if this is a result, give it its own sentence with a subject.')
    for m in SESSION_REF.finditer(t):
        add("check", "session-ref", f'"{m.group(0)}": point to the thing by its name.')
    for m in PHRASAL.finditer(t):
        add("check", "phrasal-verb", f'"{m.group(0)}": write one verb, such as "{words.PHRASAL[m.group(0).lower()]}".')
    for m in IDIOM.finditer(t):
        add("check", "idiom", f'"{m.group(0)}": write a common word with its literal meaning.')
    if len(ASIDE.findall(t)) > 1:
        add("check", "asides", f'"{s.shown()[:50]}…": {len(ASIDE.findall(t))} asides in brackets. Give one its own sentence.')
    if block.kind in ("paragraph", "item"):
        n = s.words()
        if n > MAX_WORDS:
            add("fix", "long-sentence", f'{n} words, and a sentence has at most {MAX_WORDS}: "{s.shown()[:60]}…". Split it at its link word.')
    return out


def check(doc):
    """The findings for one document, in the order of the text."""
    out = []
    for block in doc.blocks:
        for s in block.sentences:
            out += _sentence_findings(block, s)
        if block.kind in ("paragraph", "item") and len(block.sentences) > MAX_SENTENCES:
            what = "list item" if block.kind == "item" else "paragraph"
            out.append(Finding("fix", block.line, "long-paragraph",
                               f"{len(block.sentences)} sentences, and a {what} has at most {MAX_SENTENCES}: "
                               f'"{block.sentences[0].shown()[:50]}…". Start a new {what}.'))
    seen, unique = set(), []
    for f in out:
        if (f.line, f.rule, f.text) not in seen:
            seen.add((f.line, f.rule, f.text))
            unique.append(f)
    return unique
