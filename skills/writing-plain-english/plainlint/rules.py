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
# A word in the name of a menu item: "Settings", "Wi-Fi", "Node.js", or "&" in "Privacy & Security".
MENU_WORD = r"(?:&|[^\W_](?:[\w&+'’/-]|\.(?=\w))*)"
MENU_WORDS = re.compile(MENU_WORD)
FIRST_WORDS = re.compile(rf"\s*{MENU_WORD}(?:\s+{MENU_WORD}){{0,3}}")      # at most 4 words at the start, with only spaces between
OPENING = re.compile(r"[(\[\"“‘']*")   # the marks that can open a name or a question: "(Settings → Billing)"
CONTRACTION = re.compile(r"\b[A-Za-z]+(?:n['’]t|['’](?:re|ve|ll|d|m))\b"
                         r"|\b(?:it|that|there|here|what|who|where|when|why|how|he|she|let(?!['’]s\s+(?-i:Encrypt)\b))['’]s\b", re.I)
QUESTION_LEAD = re.compile(OPENING.pattern + r"(?:(?:So|But|And|Then|Or),?\s+)?")   # what can come before "Isn't" in a question
QUESTION_END = re.compile(r"\?[\"”’')\]]*$")
WH_LEAD = re.compile(QUESTION_LEAD.pattern + r"(?i:" + "|".join(words.WH) + r")\s+")      # "Why isn't the job running?"
CLAUSE_LEAD = re.compile(r"(?:,|\s(?:and|or|but))\s+$")   # "If it fails, doesn't it retry?"
TAG_LEAD = re.compile(r",\s+(?:(?:and|or)\s+)?$")         # "The job is running, isn't it?"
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
THAT_IS = re.compile(LEAD + r"[Tt]hat\s+is,")   # "That is, …" is the plain form of "i.e." that the Words table asks for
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


def _positive_example(word, rest, shown):
    """The question of m with word in place of m, up to the end of its clause: "Doesn't the export retry?" gives
    "Does the export retry?". shown turns holders back into the text of the source."""
    clause = re.split(r"\?|,|\s(?:and|or|but)\s", rest, maxsplit=1)[0]
    example = _flat(shown(word + clause.rstrip())) + "?"
    if len(example) <= 60:
        return example
    return example[:59].rsplit(" ", 1)[0] + "…"   # cut at a word


def _question_fix(t, m, shown=lambda x: x):
    """The fix for the negative contraction m in the question t, as (True when the fix takes out the "not", the fix).
    None when the usual fix applies ("is not"). A subject must come right after m: with no subject, as in
    "Can't sign in?" or "Don't merge this, OK?", the question has no "not" to take out without a change of meaning."""
    c, rest = m.group(0), t[m.end():]
    low = c.lower().replace("’", "'")
    subject = re.match(r"\s+([A-Za-z]+)", rest)
    if not low.endswith("n't") or not QUESTION_END.search(t) or not subject or subject.group(1).lower() not in words.SUBJECTS:
        return None
    word = words.POSITIVE[low] if low in words.POSITIVE else low[:-3]
    word = word and (word[0].upper() + word[1:] if c[0].isupper() else word)
    before = t[:m.start()]
    if QUESTION_LEAD.fullmatch(before):   # the Words table of SKILL.md: "Isn't the job running?" becomes "Is the job running?"
        if not word:
            return True, 'write the question with no "not" ("Is the job running?")'
        return True, f'write "{word}", with no "not" in the question ("{_positive_example(word, rest, shown)}")'
    if not word:
        return None
    if WH_LEAD.fullmatch(before):   # with no "not", "Why isn't the job running?" asks the opposite
        return False, f'write "{word}", and put "not" after the subject ("Why is the job not running?")'
    if TAG_LEAD.search(before) and re.fullmatch(r"\s+[A-Za-z]+" + QUESTION_END.pattern, rest):
        tag = _flat(c + rest[:subject.end()])
        return True, f'write the question with no "{tag}" at the end ("Is the job running?")'
    if CLAUSE_LEAD.search(before) and (low not in words.BE or subject.group(1).lower() in words.PRONOUNS):
        return True, f'write "{word}", with no "not" in the question ("{_positive_example(word, rest, shown)}")'
    return None


def dropped_negations(t):
    """The number of negative contractions in the sentence t whose fix takes out the "not". The comparison of a rewrite
    with its source does not count them, so it does not ask for a "not" that this fix took out."""
    return sum(1 for m in CONTRACTION.finditer(t) if (fix := _question_fix(t, m)) and fix[0])


def _capital(word):
    return word[0].isupper() or re.match(r"[a-z]+[A-Z]", word) is not None   # "Settings", or a name such as "iCloud"


def _name(ws):
    """True when the words ws can be the name of a menu item: 1 to 3 words, a capital letter first, no verb and no number."""
    def verb(w):
        return w.islower() and (w in words.VERBS or (w.endswith("ed") and not w.endswith("eed")))

    def number(w):
        return w[0].isdigit() or re.fullmatch(r"[A-Za-z]\d+", w) is not None   # "18", "3.12", "V1", "Q3"
    return 1 <= len(ws) <= 3 and _capital(ws[0]) and not any(map(verb, ws)) and not any(map(number, ws))


def _name_ends(w):
    """True when a name after an arrow ends before the word w."""
    return w in words.MENU_JOINS or w in words.VERBS or w in words.PRONOUNS or w == "I" or w in words.MENU_PLACES


def _name_before(text, at):
    """The start of the name at the end of text, or None. The name starts at the last word with a capital letter, and a
    mark such as "(" can come before it. at is the place of text in the sentence."""
    tokens = list(re.finditer(r"\S+", text))[-3:]
    for i in range(len(tokens) - 1, -1, -1):
        lead = OPENING.match(tokens[i].group(0)).end()
        word = tokens[i].group(0)[lead:]
        if not MENU_WORDS.fullmatch(word):
            return None
        if _capital(word):
            return at + tokens[i].start() + lead if _name([word] + [t.group(0) for t in tokens[i + 1:]]) else None
        if lead:
            return None   # a mark before a small word: no name starts here
    return None


def _name_after(text, at):
    """The end of the name at the start of text, or None. The name ends at a mark, at the end of text, or before a word
    such as "and" or "is". With no end, the name is its first word. at is the place of text in the sentence."""
    m = FIRST_WORDS.match(text)
    ws = list(MENU_WORDS.finditer(m.group(0))) if m else []
    for k in range(1, min(len(ws), 3) + 1):
        if k == len(ws) or _name_ends(ws[k].group(0)):
            return at + ws[k - 1].end() if _name([w.group(0) for w in ws[:k]]) else None
    return at + ws[0].end() if ws and _name([ws[0].group(0)]) else None   # "Settings → Billing lists each invoice."


MENU_LEAD = re.compile(r"\b(?:" + _alt(words.MENU_BEFORE) + r")(?:\s+the)?[\s(\[\"“‘']+$", re.I)


def _menu_sign(t, start, end, first):
    """True when the text shows that the names from start to end in t are a path in a menu. first is the first name."""
    after = re.match(r"\s+([a-z]+)", t[end:])
    return (MENU_LEAD.search(t[:start]) is not None or (after is not None and after.group(1) in words.MENU_PLACES)
            or first.split()[-1] in words.MENU_ROOTS)


def _menu_paths(t, arrows):
    """(start, end) of each path in a menu among the arrows of t, such as "Settings → Billing → Usage", and the arrows
    that are not in a path. An arrow is in a path when it points right, it has a short name on each side, and the text
    shows a sign of a menu, such as "Open" before the first name."""
    chains, others = [], []   # each chain: [start, end, arrows], for names that arrows join with nothing else between
    for i, a in enumerate(arrows):
        left = arrows[i - 1].end() if i else 0
        right = arrows[i + 1].start() if i + 1 < len(arrows) else len(t)
        points_left = a.group(0)[0] in "<←⇐⟵⟸"
        start = None if points_left else _name_before(t[left:a.start()], left)
        end = None if start is None else _name_after(t[a.end():right], a.end())
        if end is None:
            others.append(a)
        elif chains and chains[-1][2][-1] is arrows[i - 1] and not t[chains[-1][1]:start].strip():
            chains[-1][1:] = [end, chains[-1][2] + [a]]   # the name after the arrow before is the name before this one
        else:
            chains.append([start, end, [a]])
    paths = []
    for start, end, arrs in chains:
        if _menu_sign(t, start, end, t[start:arrs[0].start()]):
            paths.append((start, end))
        else:
            others += arrs
    return paths, sorted(others, key=lambda m: m.start())


def spaced_arrows(t):
    """The arrows of the sentence t that have a space on each side and are not in a path in a menu, as match objects.

    Such an arrow can stand for a verb, as in "Disk full → upload stopped". It can also join two steps or two names, as in
    "build → test" or "v1 → v2". An arrow with no spaces, as in "the A→B gap", is not one of them.
    """
    _, others = _menu_paths(t, list(ARROW.finditer(t)))
    return [a for a in others if t[a.start() - 1:a.start()].isspace() and t[a.end():a.end() + 1].isspace()]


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
    paths, others = _menu_paths(t, list(ARROW.finditer(t)))
    for m in others:
        add("fix", "arrow", f'"{m.group(0)}": write the verb in words ("When the disk is full, the upload stops.").')
    for start, end in paths:
        add("check", "arrow", f'"{_flat(s.shown(t[start:end]))}": if this is a path in a menu, it can stay. '
                              f'If an arrow stands for a verb, write the verb in words.')
    for m in CONTRACTION.finditer(t):
        question = _question_fix(t, m, s.shown)
        if question:
            add("fix", "contraction", f'"{m.group(0)}": {question[1]}.')
            continue
        full = _expand(m.group(0), t[m.end():])
        add("fix", "contraction", f'"{m.group(0)}": write "{full}".' if full else f'"{m.group(0)}": write the words in full.')
    for m in LATIN.finditer(t):
        full = words.LATIN.get(m.group(0).lower().replace(".", ""), "the words in English")
        add("fix", "latin", f'"{m.group(0)}": write {full if full.startswith("the ") else chr(34) + full + chr(34)}.')
    for m in TILDE.finditer(t):
        add("fix", "tilde", f'"{m.group(0)}": write "about {m.group(1)}".')
    for m in PER.finditer(t):
        nxt, as_per = m.group(1) or m.group(2), m.group(0).lower().startswith("as")
        latin = None if as_per else nxt.lower()
        if latin in words.PER_LATIN:   # "per capita": "per" does not mean "for each capita"
            after = ", after the noun" if m.group(1) else ""
            add("fix", "latin", f'"{_flat(m.group(0))}": write "{words.PER_LATIN[latin]}"{after}.')
            continue
        if latin in words.PER_LATIN_HINTS:   # "per se"
            add("check", "latin", f'"{_flat(m.group(0))}": write what it means in plain words, '
                                  f'such as "{words.PER_LATIN_HINTS[latin]}".')
            continue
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
    if m and not DUMMY_IT.match(t) and not THAT_IS.match(t):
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


def not_read(doc, whose=""):
    """A finding for each part of the text that the parser did not read, because a list there is nested too deep.
    whose names the text when it is not the text that the line numbers count, such as the source of a rewrite."""
    return [Finding("check", 0 if whose else first, "not-read",
                    f"The check did not read lines {first} to {last}{whose}, because a list there has too many levels. "
                    f"Read those lines yourself, or give the list fewer levels.")
            for first, last in doc.unread]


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
