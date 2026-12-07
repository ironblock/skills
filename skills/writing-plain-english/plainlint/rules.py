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


def _alt(entries, gap=r"\s+"):
    """One pattern for a list of phrases. gap matches the space between two words, so a line break in the text does not
    hide a phrase. For the idioms, gap also matches a hyphen: "out-of-the-box" is "out of the box"."""
    return "|".join(gap.join(map(re.escape, re.split(gap, e))) for e in sorted(entries, key=len, reverse=True))


def _flat(text):
    """A match on one line, as a finding shows it."""
    return " ".join(text.split())


ARROW = re.compile(r"[→⇒⟶⟹➜➔➡←⇐⟵⟸]|(?<![-<=!])(?:-+|=+)>|(?<![<-])<-+(?![->])")   # not "<->", "<=>", "<=" or ">="
CONTRACTION = re.compile(r"\b[A-Za-z]+(?:n['’]t|['’](?:re|ve|ll|d|m))\b"
                         r"|\b(?:it|that|there|here|what|who|where|when|why|how|he|she|let(?!['’]s\s+(?-i:Encrypt)\b))['’]s\b", re.I)
# The last full stop can be missing ("e.g SQS", "etc and"). With no full stop, "eg", "ie", "etc" and "vs" match only in
# small letters, because "VS Code" and "Visual Studio (VS)" are names.
LATIN = re.compile(r"(?<![\w./])(?:e\.g\.?|i\.e\.?|etc\.|cf\.|viz\.|(?-i:(?:eg|ie|etc|vs)\.?|(?:Eg|Ie|Vs)\.))(?![\w/])", re.I)
TILDE = re.compile(r"(?<!~)~\s?([$€£¥]?\d[\w.,:]*)")   # "~~3 tests~~" is struck-through text, not "about 3"
PER = re.compile(r"\b(?:as\s+)?per(?:-(\w+)|\s+(⟦\d+⟧|\w+))", re.I)
CODE_POSSESSIVE = re.compile("(⟦\\d+⟧)['’]s\\b")
LEAD = r"^(?:(?:So|But|And|Then),?\s+)?"   # a pronoun after one of these words still starts the sentence
PRONOUN_START = re.compile(
    LEAD + r"([Ii]t|[Tt]his|[Tt]hat|[Tt]hese|[Tt]hose|[Tt]hey)\s+(is|was|are|were|has|have|had|will|can|could|may|might|must"
    r"|should|does|did|means|shows|makes|gives|needs|keeps|holds|lets|happens|works|fails|causes|leaves|adds|removes|changes)\b")
DUMMY_IT = re.compile(LEAD + r"[Ii]t\s+(?:is|was)\s+(?:not\s+)?(?:known|possible|likely|unlikely|unclear|clear|true|important"
                      r"|necessary|safe|easy|hard|time|better|enough|confirmed|verified|tested|proven|certain|sure|obvious|expected"
                      r"|unknown)\b")
# Not an item of a list ("dev, staging and production"): the word after the -ing word is not "and" or "or", and no comma.
ING_CLAUSE = re.compile(r",\s+(?:(?:thereby|thus|hence)\s+)?(?!including\b|according\b|following\b|using\b|depending\b"
                        r"|assuming\b|starting\b|during\b|nothing\b|anything\b|something\b|everything\b)([a-z]+ing)\b"
                        r"(?!,|\s+(?:and|or)\b)")
REF_VERBS = "discussed|mentioned|noted|described|agreed|shown|stated|explained|outlined"
SESSION_REF = re.compile(r"\b(?:as\s+(?:" + REF_VERBS + r")|(?:the|see|listed|" + REF_VERBS + r")\s+(?:\w+\s+)?"
                         r"(?:(?:above|below)\b(?!\s+[~≈$€£¥+-]?\d)|earlier\b)"   # "above" or "below" before a number is a comparison: "the heap below 4 GB"
                         r"|the\s+former|the\s+latter|aforementioned)\b", re.I)
PHRASAL = re.compile(r"\b(?:" + _alt(words.PHRASAL) + r")\b", re.I)
IDIOM = re.compile(r"\b(?:" + _alt(words.IDIOMS, r"[\s-]+") + r")s?\b", re.I)


def _next_word(after):
    """The first word of after, or the second when the first is an adverb: "already merged" gives "merged"."""
    w = re.findall(r"[a-z]+", after[:40].lower().split(".")[0])
    return w[1] if len(w) > 1 and w[0] in words.ADVERBS else (w[0] if w else "")


def _expand(c, after=""):
    """The words that the contraction c stands for, or None. after is the text after c: it tells "has" and "had"."""
    low = c.lower().replace("’", "'")
    nxt = _next_word(after)
    if low.endswith("'s") and low != "let's" and nxt in words.HAS_NEXT:
        return c[:-2] + " has"
    if low.endswith("'d") and (nxt in words.HAD_NEXT or (nxt.endswith("ed") and not nxt.endswith("eed"))):
        return c[:-2] + " had"
    if low in words.CONTRACTIONS:
        return words.CONTRACTIONS[low]
    for tail, full in (("n't", " not"), ("'re", " are"), ("'ve", " have"), ("'ll", " will"), ("'d", " would"), ("'m", " am")):
        if low.endswith(tail):
            return c[:-len(tail)] + full
    return None


def _unit(word):
    low = word.lower()
    return low in words.UNITS or (low.endswith("s") and low[:-1] in words.UNITS)


def _prose(block):
    """A block that gets the length rules. A paragraph that is all bold counts as a heading elsewhere, but it is still prose."""
    return block.kind in ("paragraph", "item") or block.bold_line


def _sentence_findings(block, s):
    t, out = s.text, []

    def add(level, rule, text):
        out.append(Finding(level, s.line, rule, text))

    if ";" in t:
        add("fix", "semicolon", f'"{_flat(s.shown())[:60]}…": write two sentences.')
    for m in ARROW.finditer(t):
        add("fix", "arrow", f'"{m.group(0)}": write the verb in words ("When the disk is full, the upload stops.").')
    for m in CONTRACTION.finditer(t):
        full = _expand(m.group(0), t[m.end():])
        add("fix", "contraction", f'"{m.group(0)}": write "{full}".' if full else f'"{m.group(0)}": write the words in full.')
    for m in LATIN.finditer(t):
        full = words.LATIN.get(m.group(0).lower().replace(".", ""), "the words in English")
        add("fix", "latin", f'"{m.group(0)}": write {full if full.startswith("the ") else chr(34) + full + chr(34)}.')
    for m in TILDE.finditer(t):
        add("fix", "tilde", f'"{m.group(0)}": write "about {m.group(1)}".')
    for m in PER.finditer(t):
        nxt, as_per = m.group(1) or m.group(2), m.group(0).lower().startswith("as")
        if m.group(2) and not as_per and (_unit(nxt) or nxt[0].isdigit()):
            continue   # a unit or a rate: "40 requests per second", "1 failure per 1,000 requests"
        if m.group(1) and t[m.start() - 1:m.start()] == "-" and _unit(nxt):
            continue   # a unit with hyphens: "requests-per-second"
        held = s.kind_of(HOLDER.match(nxt)) if HOLDER.match(nxt) else None
        said, nxt = _flat(s.shown(m.group(0))), s.shown(nxt)
        if m.group(1):
            add("fix", "per", f'"{said}": write "for each {nxt}", after the noun ("a limit for each job").')
        elif as_per or held in ("url", "quote") or nxt.lower() in ("the", "a", "an", "this", "that", "our", "your"):
            add("fix", "per", f'"{said}": name the source in words ("as the design note says").')
        else:
            add("fix", "per", f'"{said}": write "for each {nxt}". If "per" means "as the {nxt} says", name the source in words.')
    for m in CODE_POSSESSIVE.finditer(t):
        if s.kind_of(HOLDER.match(m.group(1))) == "code":
            code = s.shown(m.group(1))
            add("fix", "code-possessive", f'"{code}\'s": write "the … of {code}".')
    m = PRONOUN_START.match(t)
    if m and not DUMMY_IT.match(t):
        add("check", "pronoun-start", f'"{m.group(1)} {m.group(2)}": if "{m.group(1)}" stands for a thing in the sentence before, '
                                      f'write the noun.')
    for m in ING_CLAUSE.finditer(t):
        add("check", "ing-clause", f'"{_flat(m.group(0))}": if this is a result, give it its own sentence with a subject.')
    for m in SESSION_REF.finditer(t):
        add("check", "session-ref", f'"{_flat(m.group(0))}": point to the thing by its name.')
    for m in PHRASAL.finditer(t):
        # a letter such as "İ" matches "i" in the pattern, but its small form is not "i", so the list may not have the words
        verb = words.PHRASAL.get(_flat(m.group(0)).lower())
        add("check", "phrasal-verb", f'"{_flat(m.group(0))}": write one verb' + (f', such as "{verb}".' if verb else "."))
    for m in IDIOM.finditer(t):
        add("check", "idiom", f'"{_flat(m.group(0))}": write a common word with its literal meaning.')
    if len(ASIDE.findall(t)) > 1:
        add("check", "asides", f'"{_flat(s.shown())[:50]}…": {len(ASIDE.findall(t))} asides in brackets. Give one its own sentence.')
    if _prose(block):
        n = s.words()
        if n > MAX_WORDS:
            add("fix", "long-sentence", f'{n} words, and a sentence has at most {MAX_WORDS}: "{_flat(s.shown())[:60]}…". Split it at its link word.')
    return out


def each(doc):
    """The findings for one document, in the order of the text. A match that is twice on one line gives two findings."""
    out = []
    for block in doc.blocks:
        for s in block.sentences:
            out += _sentence_findings(block, s)
        if _prose(block) and len(block.sentences) > MAX_SENTENCES:
            what = "list item" if block.kind == "item" else "paragraph"
            out.append(Finding("fix", block.line, "long-paragraph",
                               f"{len(block.sentences)} sentences, and a {what} has at most {MAX_SENTENCES}: "
                               f'"{_flat(block.sentences[0].shown())[:50]}…". Start a new {what}.'))
    return out


def unique(findings):
    """The findings with each line, rule and text once."""
    seen, out = set(), []
    for f in findings:
        if (f.line, f.rule, f.text) not in seen:
            seen.add((f.line, f.rule, f.text))
            out.append(f)
    return out


def check(doc):
    """The findings for one document, in the order of the text. Two findings with the same line, rule and text are one."""
    return unique(each(doc))
