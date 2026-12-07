"""The checks on a rewrite against its source.

A pattern can tell that a code span, a number or a link of the source is not in the rewrite, so those
are "fix" findings. A code span that the rewrite has only in text that the check does not read, such as a
block quote, is a "check" finding. A pattern can only count hedges, conditions and link words, so a changed
count is a "check" finding. An equal count does not prove an equal claim: a judge has to read both texts for that.

Each sentence of the rewrite is matched to the sentence of the source that has most of its words. The match gives a
finding the line of the rewrite where it applies. The match also shows where the rewrite of one sentence makes a change
that the Words table of SKILL.md asks for, such as "while" to "although". That change moves a word to another class,
so the counts read the word of the source as the word of the rewrite. A pattern cannot tell whether such a change is
right, because "while", "as" and an arrow can also stand for a time. So each such change gets its own hint, and the
hint says when the change is right.
"""
import collections
import html
import re
from dataclasses import dataclass

from . import rules, words
from .document import HOLDER, NUMBER
from .rules import LATIN, Finding

LONGER = 1.4        # a rewrite with more than 1.4 times the words of its source gets a finding
HEADING_WORDS = 6   # a longer heading is a title or a sentence, and a rewrite may reword those
MATCH = 0.5         # a sentence of the rewrite matches a sentence of the source that has at least half of its words
ALSO_AT = 5         # a finding with more than 6 other lines names 5 of them, and the number of the rest
EMOJI = re.compile(r"(?<![\w:])(?::[a-z0-9_+'-]+:)+(?![\w:])")   # ":+1:" and ":100:" are emoji, not numbers
MONTH = re.compile(r"\bMay\b")
WORD = re.compile(r"⟦\d+⟧|␣|[^\W_]+")   # a word, or a mark for code or a quotation
# A reference link is defined on a line of its own: "[rb]: https://example.test/runbook".
REF_DEFINITION = re.compile(r"[ ]{0,3}\[([^\]]+)\]:[ \t]*<?")
# The hint for each change of the Words table. A pattern cannot tell whether the word of the source was a time.
WHILE_HINT = ('"while" in the source is "{}" in the rewrite. The change is right when "while" is a contrast. '
              'When "while" is a time, as in "while the job runs", keep "while".')
AS_HINT = ('"as" in the source is "because" in the rewrite. The change is right when "as" gives a reason. '
           'When "as" gives a time, write "when".')
ARROW_HINT = ('An arrow in the source is "so" in the rewrite. The change is right when the arrow stands for a cause. '
              'When the arrow stands for a step or a time, write "then" or "when".')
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


def _pattern(piece):
    """A pattern for piece in a raw text, where a line break can stand for a space."""
    return re.compile(r"(?<!\w)" + r"\s+".join(map(re.escape, piece.split())) + r"(?!\w)")


def _prose(s):
    """The prose of the sentence s, as Document.prose() gives it: quotations as written, other held text as one mark."""
    return _squash(HOLDER.sub(lambda m: s.shown(m.group(0)) if s.kind_of(m) == "quote" else "␣", s.text))


def _no_month(sentence):
    """Take out "May" the month, so that only "may" the hedge is counted.

    "May" is the hedge only when it starts the sentence and no number follows it: "May 5" is a date.
    """
    def month(m):
        first = not re.search(r"[^\W_]", sentence[:m.start()])
        return m.group(0) if first and not re.match(r",?\s*\d", sentence[m.end():]) else "␣"
    return MONTH.sub(month, sentence)


def _word_before(text, at):
    m = re.search(r"(\w+)\s+$", text[:at])
    return m.group(1) if m else ""


def _word_after(text, at):
    m = re.match(r"[\s-]+(\w+)", text[at:])
    return m.group(1) if m else ""


def _not_link_so(prose):
    """The prose with a mark in place of each "so" that is not a link word: "say so", "is so important", "so far".

    "so" with "that" after it, or two words after it, stays a link word: "so that it retries", "so slow that it fails".
    After a comma, or at the start of a sentence, "so far" and "so many" are a link word and a phrase: ", so many
    requests failed".
    """
    def mark(m):
        rest = prose[m.end():]
        if rest.startswith("-"):   # "so-called"
            return "␣"
        if re.match(r"(?:\s+[\w'-]+){0,2}\s+that\b", rest):
            return m.group(0)
        before, after = _word_before(prose, m.start()), re.findall(r"[\w']+", rest[:40])[:2] + ["", ""]
        if before in words.SO_AFTER or (before == "and" and after[0] == "on"):
            return "␣"
        clause = after[0] in ("much", "many") and after[1] in words.CLAUSE_STARTS
        return "␣" if before and after[0] in words.SO_BEFORE and not clause else m.group(0)
    return re.sub(r"(?<![\w'])so(?![\w'])", mark, prose)


def _place(text, start, end):
    """(the word before, the word after) the piece of text from start to end, in small letters and with no ending.

    An article does not count, and code or a quotation is one mark. "" stands for the start or the end of the text.
    A word of the Words table that takes the place of another word has the same place: "stopped, as the disk" and
    "stopped because the disk" both give ("stopp", "disk").
    """
    def words_of(piece):
        return ["␣" if w.startswith("⟦") else _stem(w) for w in WORD.findall(piece.lower()) if w not in words.NOT_A_PLACE]
    before, after = words_of(text[:start]), words_of(text[end:])
    return (before[-1] if before else "", after[0] if after else "")


def _word_places(text, word):
    """(start, end) of each place of the word in the text, but not as a part of a longer word: "doc-as-code" has no "as"."""
    return [m.span() for m in re.finditer(r"(?<![\w'-])" + re.escape(word) + r"(?![\w'-])", text)]


def _count(prose, dropped):
    """The words of each class in the prose of one sentence, as {class: Counter}. dropped is the number of "n't" that
    the check tells the writer to take out of a question."""
    out = {}
    for cls, entries in words.CLASSES.items():
        out[cls] = collections.Counter()
        for e in entries:
            pat = r"(?<=[a-z])n't(?![\w'])" if e == "n't" else r"(?<![\w'])" + r"\s+".join(map(re.escape, e.split())) + r"(?![\w'])"
            n = len(re.findall(pat, prose)) - (dropped if e == "n't" else 0)
            if n > 0:
                out[cls][e] = n
    return out


def _stem(word):
    """The word with no "s", "ed" or "ing" at its end, so that "fails", "failed" and "failing" match "fail"."""
    for end, shortest in (("ing", 6), ("ed", 5), ("s", 4)):
        if word.endswith(end) and len(word) >= shortest and not word.endswith("ss"):
            return word[:-len(end)]
    return word


def _code_text(original):
    """The code of a code holder as Document.code has it, with no backticks or tags around it."""
    if len(original) > 1 and original[0] == original[-1] == "`":
        return _squash(original[1:-1])
    return _squash(html.unescape(re.sub(r"^<[^>]*>|</[^>]*>$", "", original)))


@dataclass
class _Read:
    """One sentence, as the comparison reads it."""
    line: int
    words: set        # its words in small letters, with the words of its code: these match it to a sentence of the other text
    counts: dict      # {class: Counter} of the words of each class of words.CLASSES
    numbers: collections.Counter
    code: collections.Counter
    plain: str        # the prose with code and URLs as one mark, as Document.prose() gives it
    prose: str        # the prose in small letters that the counts read, with a mark for each "so" that is not a link word
    arrows: list      # the place of each arrow with a space on each side, as _place gives it


def _read(doc, code_numbers=False):
    """Each sentence of doc as the comparison reads it. With code_numbers, the numbers of its code spans count too."""
    out = []
    for _, s in doc.sentences():
        prose = _not_link_so(_no_month(_prose(s)).lower().replace("’", "'"))
        code = [_code_text(s.shown(m.group(0))) for m in HOLDER.finditer(s.text) if s.kind_of(m) == "code"]
        plain = _squash(s.resolve(s.text, plain=True))
        found = NUMBER.findall(EMOJI.sub(" ", plain)) + [n for c in code if code_numbers for n in NUMBER.findall(c)]
        # The check tells the writer to take the "not" out of "Isn't the job running?", so that "n't" is not a claim to keep.
        counts = _count(prose, rules.dropped_negations(s.text))
        out.append(_Read(line=s.line, words={_stem(w) for w in re.findall(r"[a-z0-9]+", s.shown().lower())}, counts=counts,
                         numbers=collections.Counter(map(_number_key, found)), code=collections.Counter(code), plain=plain,
                         prose=prose, arrows=[_place(s.text, *a.span()) for a in rules.spaced_arrows(s.text)]))
    return out


def _match(old, new):
    """For each sentence of new, the index of the sentence of old that it rewrites, or None.

    The sentence of old is the one that shares the most words with it. A word that many sentences have counts for less:
    "the" tells little, and "spool" tells much. With less than half of the weight of its words in that sentence, a
    sentence of new is new. On a tie, the sentence that comes after the last match wins, as a rewrite keeps the order.
    """
    df = collections.Counter(w for s in old + new for w in s.words)
    out, last = [], -1
    for s in new:
        best, score = None, 0.0
        for i, o in enumerate(old):
            shared = sum(1 / df[w] for w in s.words & o.words)
            if shared > score or (shared == score and best is not None and abs(i - last - 1) < abs(best - last - 1)):
                best, score = i, shared
        total = sum(1 / df[w] for w in s.words)
        out.append(best if total and score / total >= MATCH else None)
        last = out[-1] if out[-1] is not None else last
    return out


def _groups(old, match):
    """For each sentence of old, the indexes of the sentences of new that rewrite it."""
    out = [[] for _ in old]
    for j, i in enumerate(match):
        if i is not None:
            out[i].append(j)
    return out


def _gained(o, rewrite, cls):
    """The words of the class that the sentences rewrite have more of than the sentence o, once for each more."""
    return list((sum((n.counts[cls] for n in rewrite), collections.Counter()) - o.counts[cls]).elements())


def _in_place(old_places, rewrite, word, most):
    """The lines of the rewrite where the word takes the place of one of old_places, at most `most` of them.

    rewrite is the list of the sentences that rewrite one sentence of the source. The word takes the place of an old word
    when it has the same word before it and after it, as _place gives them. A split at the word keeps its place too:
    "Disk filled → upload stopped" and "The disk filled. So the upload stopped." Each old place counts once.
    """
    left, out, text, starts = collections.Counter(old_places), [], "", []
    for n in rewrite:
        starts.append((len(text), n.line))
        text += n.prose + " "
    for start, end in _word_places(text, word):
        place = _place(text, start, end)
        if len(out) < most and left[place] > 0:
            left[place] -= 1
            out.append(next(line for at, line in reversed(starts) if at <= start))
    return out


def _table_changes(old, new, groups):
    """(the counts of each sentence of old, the hints). The counts read each change of the Words table that the rewrite of
    the sentence makes as the word of the rewrite. Each such change gets a hint, as (line, text), because a pattern cannot
    tell whether the change is right.

    "while" that becomes a word of contrast, such as "although" or "But" after a split, counts as that word.
    "as" that becomes "because", and an arrow that becomes "so", count as that link word, but only in the same place.
    So a new link word in another place of the sentence, or in another sentence, still gives its finding.
    """
    out, hints = [], []
    for o, group in zip(old, groups):
        rewrite = [new[j] for j in group]
        counts = {cls: collections.Counter(c) for cls, c in o.counts.items()}
        lost_while = o.counts["conditions"]["while"] - sum(n.counts["conditions"]["while"] for n in rewrite)
        for w in _gained(o, rewrite, "counter-clauses")[:max(0, lost_while)]:
            counts["conditions"]["while"] -= 1
            counts["counter-clauses"][w] += 1
            hints.append((next(n.line for n in rewrite if n.counts["counter-clauses"][w]), WHILE_HINT.format(w)))
        lost_as = len(_word_places(o.prose, "as")) - sum(len(_word_places(n.prose, "as")) for n in rewrite)
        lost_arrows = len(o.arrows) - sum(len(n.arrows) for n in rewrite)
        for places, lost, link, hint in (([_place(o.prose, *p) for p in _word_places(o.prose, "as")], lost_as, "because", AS_HINT),
                                         (o.arrows, lost_arrows, "so", ARROW_HINT)):
            gained = sum(n.counts["link words"][link] for n in rewrite) - counts["link words"][link]
            for line in _in_place(places, rewrite, link, min(lost, gained)):
                counts["link words"][link] += 1
                hints.append((line, hint))
        out.append(counts)
    return out, hints


def _new_places(cls, counts, new, match, groups):
    """The lines of new with more words of the class than the matched sentence of the source has. The words of the
    source sentence go to its rewrite in order, so "so" that becomes "therefore" is not new."""
    lines = [n.line for n, i in zip(new, match) if i is None and n.counts[cls]]
    for c, group in zip(counts, groups):
        left = sum(c[cls].values())
        for j in group:
            here = sum(new[j].counts[cls].values())
            if here > left:
                lines.append(new[j].line)
            left = max(0, left - here)
    return lines


def _lost_places(cls, fewer, counts, new, groups):
    """For each sentence of the source with more words of the class than its rewrite has, the first line of its rewrite.
    Only a sentence with one of the words fewer counts. 0 for a sentence that the rewrite does not have."""
    return [new[group[0]].line if group else 0 for c, group in zip(counts, groups)
            if any(c[cls][e] for e in fewer) and sum(c[cls].values()) > sum(sum(new[j].counts[cls].values()) for j in group)]


def _item_line(old_items, new_items, key, used, new, groups):
    """The line of new for one lost item: the first line of the rewrite of the sentence of the source that has the item,
    when that rewrite does not have it. 0 when the item is in no sentence, or the rewrite drops its sentence.

    old_items and new_items give the items of each sentence as a Counter. used counts the items that each sentence of
    the source has given already, so that a second lost item comes from the next sentence that lost one.
    """
    for i, group in enumerate(groups):
        if old_items[i][key] - sum(new_items[j][key] for j in group) - used[i, key] > 0:
            used[i, key] += 1
            return new[group[0]].line if group else 0
    return 0


def _at(lines):
    """(the line of a finding, the words that name its other lines). Line 0 is a place that the rewrite does not have."""
    lines = sorted({n for n in lines if n})
    rest = [f"L{n}" for n in lines[1:]]
    if not rest:
        return (lines[0] if lines else 0), ""
    if len(rest) > ALSO_AT + 1:   # "and 1 other line" is not shorter than its name
        return lines[0], f" Also at {', '.join(rest[:ALSO_AT])} and {len(rest) - ALSO_AT} other lines."
    return lines[0], " Also at " + (", ".join(rest[:-1]) + " and " + rest[-1] if len(rest) > 1 else rest[0]) + "."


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
    """The raw text with the code and the link targets of the document taken out. Its line breaks stay.

    A piece of this text that is not in the prose is in text that the check does not read, such as a block quote.
    """
    text = doc.raw
    for piece in sorted({_squash(c) for c in doc.code} | set(doc.links), key=len, reverse=True):
        if piece.strip():
            text = _pattern(piece).sub(lambda m: " " + "\n" * m.group(0).count("\n"), text)
    return text


def _line_of(text, piece):
    """The line of text where piece first is, or 0."""
    m = _pattern(piece).search(text)
    return text.count("\n", 0, m.start()) + 1 if m else 0


def _bare_line(new, code):
    """The line of the first sentence of new that has the code in its prose, with no backticks."""
    return next((n.line for n in new if _has(n.plain, code)), 0)


def _missing_code(old, new, old_read, new_read, groups):
    old_code, new_code = collections.Counter(map(_squash, old.code)), collections.Counter(map(_squash, new.code))
    prose, unread = _squash(new.prose()), _unread(new)
    used, old_items, new_items = collections.Counter(), [r.code for r in old_read], [r.code for r in new_read]

    def place(code):
        return _item_line(old_items, new_items, code, used, new_read, groups)
    out = []
    for code, lost in (old_code - new_code).items():
        shown = code if len(code) <= 60 else code[:57] + "…"
        kept = new_code[code]
        if kept:
            bare = _has(prose, code)
            where = "The rewrite also has it with no backticks: add them." if bare else "Put it back on its claim."
            out.append(Finding("fix", _bare_line(new_read, code) if bare else place(code), "missing-code",
                               f"`{shown}` is in backticks {old_code[code]} times in the source "
                               f"and {kept} {'time' if kept == 1 else 'times'} in the rewrite. {where}"))
        elif _has(prose, code):
            out += [Finding("fix", _bare_line(new_read, code), "missing-code", f"`{shown}` is in the source and not in the rewrite. "
                                                                               "It is in the rewrite with no backticks: add them.")
                    for _ in range(lost)]
        elif _has(_squash(unread), code):
            out += [Finding("check", _line_of(unread, code), "missing-code",
                            f"`{shown}` is in the source. In the rewrite, it is only in text that the "
                            "check does not read, such as a block quote. Check that its claim still has it.")
                    for _ in range(lost)]
        else:
            out += [Finding("fix", place(code), "missing-code", f"`{shown}` is in the source and not in the rewrite. Put it back.")
                    for _ in range(lost)]
    return out


def _link_uses(raw, url):
    """(place, text of the link or None) for each use of the link url in the raw text.

    A reference link is used where its label is, as in "[the runbook][rb]", and not on the line "[rb]: https://…" that
    defines it. A URL that only starts with url, such as url + "/more", is not a use.
    """
    out = []
    for m in re.finditer(re.escape(url) + r"(?=[/.,]*(?:[\s)\]>\"'|]|$))", raw):
        line_start = raw.rfind("\n", 0, m.start()) + 1
        d = REF_DEFINITION.match(raw, line_start)
        if d and d.end() == m.start():
            label = re.escape(d.group(1))
            for u in re.finditer(r"\[([^\]]*)\]\[" + label + r"\]|\[" + label + r"\](?:\[\])?(?![\[(:])", raw, re.I):
                out.append((u.start(), u.group(1) or d.group(1)))
        else:
            label = re.search(r"\[([^\]|]+)[\]|]\(?\s*<?$", raw[line_start:m.start()])
            out.append((m.start(), label.group(1) if label else None))
    return out


def _sentence_at(read, line, label):
    """The index of the sentence of read at the line of the raw text, or None.

    Of the sentences that start on that line, or on the last line before it that has a start, the one with the text of
    the link wins: "[the runbook](…)". With no such text, the first one wins.
    """
    starts = [r.line for r in read if r.line <= line]
    if not starts:
        return None
    on_line = [i for i, r in enumerate(read) if r.line == max(starts)]
    return next((i for i in on_line if label and _key(label) in _key(read[i].plain)), on_line[0])


def _links(doc, read):
    """For each sentence of read, a Counter of the links that it uses. A link ends with no "/", "." or ","."""
    out = [collections.Counter() for _ in read]
    for url in {u.rstrip("/.,") for u in doc.links if u.rstrip("/.,")}:
        for at, label in _link_uses(doc.raw, url):
            i = _sentence_at(read, doc.raw.count("\n", 0, at) + 1, label)
            if i is not None:
                out[i][url] += 1
    return out


def _count_findings(a, b, counts, new_read, match, groups):
    """The findings for each class of words.CLASSES whose count changed in the way that can change a claim.
    a and b are the counts of the source and of the rewrite. counts are the counts of each sentence of the source."""
    out = []
    for cls in words.CLASSES:
        na, nb = sum(a[cls].values()), sum(b[cls].values())
        if cls == "link words" and nb > na:
            more = [e for e in words.CLASSES[cls] if b[cls][e] > a[cls][e]]
            line, also = _at(_new_places(cls, counts, new_read, match, groups))
            out.append(Finding("check", line, "more-link-words", f"{na} in the source and {nb} in the rewrite ({_changes(a[cls], b[cls], more)}). "
                                                                 f"A link word that the source does not have is a new claim.{also}"))
        elif cls != "link words" and nb < na:
            fewer = [e for e in words.CLASSES[cls] if b[cls][e] < a[cls][e]]
            line, also = _at(_lost_places(cls, fewer, counts, new_read, groups))
            out.append(Finding("check", line, "fewer-" + cls.replace(" ", "-"),
                               f"{na} in the source and {nb} in the rewrite ({_changes(a[cls], b[cls], fewer)}). "
                               f"Find each one in the source and check that its claim still has it.{also}"))
    return out


def _changes(a, b, entries):
    """The count of each entry in the source and in the rewrite: '"so" from 0 to 1'. The text has no arrow, because the
    check tells the writer to write an arrow in words."""
    return ", ".join(f'"{e}" from {a[e]} to {b[e]}' for e in entries)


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
    old_read, new_read = _read(old), _read(new, code_numbers=True)
    match = _match(old_read, new_read)
    groups = _groups(old_read, match)
    out = _missing_code(old, new, old_read, new_read, groups)
    used, old_items, new_items = collections.Counter(), [r.numbers for r in old_read], [r.numbers for r in new_read]
    for n in _lost(_numbers(old), _numbers(new, new.code), key=_number_key):
        line = _item_line(old_items, new_items, _number_key(n), used, new_read, groups)
        out.append(Finding("fix", line, "missing-number", f'"{n}" is in the source and not in the rewrite. Put it back on its claim.'))
    used, old_items, new_items = collections.Counter(), _links(old, old_read), _links(new, new_read)
    for url in _lost((u.rstrip("/.,") for u in old.links if u), (u.rstrip("/.,") for u in new.links if u)):
        line = _item_line(old_items, new_items, url, used, new_read, groups)
        out.append(Finding("fix", line, "missing-link", f"<{_squash(url)}> is in the source and not in the rewrite. Put it back."))

    counts, hints = _table_changes(old_read, new_read, groups)
    out += [Finding("check", line, "words-table", text) for line, text in hints]
    a = {cls: sum((c[cls] for c in counts), collections.Counter()) for cls in words.CLASSES}
    b = {cls: sum((n.counts[cls] for n in new_read), collections.Counter()) for cls in words.CLASSES}
    out += _count_findings(a, b, counts, new_read, match, groups)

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
