"""The word lists of the checks. Each list is short on purpose: add an entry when a real text shows the need."""

# A contraction and the words that it stands for. Any other "…n't" is handled by a pattern.
# None: no one set of words fits, so the finding says to write the words in full.
CONTRACTIONS = {
    "can't": "cannot", "won't": "will not", "shan't": "will not", "ain't": None, "it's": "it is", "that's": "that is",
    "there's": "there is", "here's": "here is", "what's": "what is", "who's": "who is", "where's": "where is",
    "when's": "when is", "why's": "why is", "how's": "how is", "he's": "he is", "she's": "she is",
    "let's": "let us", "i'm": "I am",
    "i'd": "I would", "i've": "I have", "i'll": "I will", "we're": "we are", "we've": "we have",
    "we'll": "we will", "we'd": "we would", "they're": "they are", "they've": "they have",
    "they'll": "they will", "you're": "you are", "you've": "you have", "you'll": "you will",
    "it'll": "it will", "that'll": "that will",
}

# The word for a negative contraction that starts a question: "Isn't the job running?" becomes "Is the job running?".
# A contraction that is not in this list loses its "n't": "Doesn't" becomes "Does". None: no one word fits.
POSITIVE = {"can't": "can", "won't": "will", "shan't": "shall", "ain't": None}

# "'s" is "has", and "'d" is "had", before these words: "it's been" is "it has been". A word that ends in "-ed" after "'d"
# is also "had": "they'd merged". One adverb can come between: "they'd already merged".
HAS_NEXT = ("been", "got", "gotten", "had")
HAD_NEXT = ("been", "had", "got", "gone", "done", "seen", "better", "made", "said", "found", "sent", "built", "taken",
            "given", "written", "known", "told")
ADVERBS = ("already", "never", "just", "ever", "not", "also", "still", "always", "only", "recently")

# Each key is the abbreviation with no full stops, so "e.g." and "e.g" find the same entry.
LATIN = {"eg": "for example", "ie": "that is", "etc": "the items by name", "cf": "compare", "viz": "that is",
         "vs": "against"}

# "per" stays in a unit: "requests per second". The plural of a unit is also a unit.
UNITS = ("second", "sec", "minute", "min", "hour", "hr", "day", "week", "month", "year", "cent", "request", "token", "run",
         "call", "ns", "µs", "μs", "ms", "s", "kb", "mb", "gb", "tb", "kib", "mib", "gib", "tib", "core", "node", "user",
         "gpu", "step", "turn", "byte", "line", "item")

# "per" in a Latin phrase: the word after "per", and the words to write instead.
PER_LATIN = {"capita": "for each person", "annum": "each year"}
# The meaning of these phrases depends on the sentence, so the finding is a hint: the word after "per", and one plain meaning.
PER_LATIN_HINTS = {"se": "by itself"}

# An arrow between short names is a path in a menu: "Settings → Billing → Usage". A name has no verb. A word in small
# letters that is in this list is a verb, and so is a word in small letters that ends in "-ed", such as "stopped".
VERBS = ("is", "are", "was", "were", "be", "been", "has", "have", "had", "does", "did", "will", "can", "must", "should",
         "would", "could", "may", "might")
# A name after the last arrow ends at a mark, at the end of the sentence, or before one of these words:
# "Open Settings → Billing and copy the key."
MENU_JOINS = ("and", "or", "to", "then", "in", "on", "at", "for", "from", "under", "with")

# A generic phrasal verb, and one verb that can take its place.
PHRASAL = {
    "look into": "investigate", "looks into": "investigates", "looked into": "investigated",
    "figure out": "find", "figures out": "finds", "figured out": "found", "find out": "find", "found out": "found",
    "end up": "become", "ends up": "becomes", "ended up": "became", "turn out": "prove to be",
    "turns out": "proves to be", "turned out": "proved to be", "come up with": "propose",
    "came up with": "proposed", "run into": "meet", "ran into": "met", "runs into": "meets",
    "get rid of": "remove", "carry out": "do", "carried out": "did", "point out": "say", "pointed out": "said",
}

IDIOMS = ("footgun", "yak shave", "yak-shave", "bikeshed", "low-hanging fruit", "boil the ocean", "rabbit hole",
          "under the hood", "out of the box", "on the fly", "ballpark", "moving target", "silver bullet",
          "in the weeds", "happy path", "long tail", "north star", "table stakes", "heavy lifting")

# Words of a claim that a rewrite must keep. The compare counts each class in the source and in the rewrite.
HEDGES = ("may", "might", "could", "possibly", "probably", "likely", "only", "just", "by itself", "alone",
          "appears", "seems", "suggests", "about", "roughly", "usually", "often", "sometimes")
CONDITIONS = ("if", "unless", "only after", "otherwise", "when", "until", "except", "while")
NEGATIONS = ("not", "no", "never", "none", "nothing", "nobody", "neither", "nor", "cannot", "without", "n't")
COUNTERS = ("but", "however", "although", "though", "yet", "whereas", "nevertheless", "despite")
LINKS = ("because", "so", "since", "therefore", "thus", "hence")
CLASSES = {"hedges": HEDGES, "conditions": CONDITIONS, "negations": NEGATIONS, "counter-clauses": COUNTERS,
           "link words": LINKS}
