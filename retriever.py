"""Retrieval for the Erasmus helper (plain Python, no external libraries).

Three search methods are implemented so that they can be compared:
  - TF-IDF with cosine similarity on words (Manning et al., 2008)
  - BM25 (Robertson & Zaragoza, 2009)
  - TF-IDF on character n-grams (3 to 5 letters inside each word), which can
    match different forms of a word, such as "month" and "monthly"

Both use the same text preparation (lower case, no accents, stop words removed,
very light stemming), so any difference comes from the ranking method itself.

The formulas are the same as in scikit-learn's TfidfVectorizer (unigrams and
bigrams, sublinear tf, smoothed idf, L2 normalisation) and in the rank_bm25
library (BM25Okapi: k1 = 1.5, b = 0.75, epsilon = 0.25), but written out here
so that the program needs nothing to install for the search itself.
"""
import json
import math
import os
import re
import unicodedata
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))

STOP_WORDS = set(
    """a an the and or of to in on at for with from by is are was were be been do does did
    i you we it its this that these those my me your our can could should would will shall
    how what when where which who whom whose why there here as if than then so not no yes
    about into over under after before during up down out off per also any some more most
    other such only own same too very get need want know much many long often please tell""".split()
)


def strip_accents(text):
    return "".join(
        c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c)
    )


def light_stem(word):
    """Very small suffix stripper."""
    for suffix in ("ations", "ation", "ings", "ing", "ies", "es", "ed", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            if suffix == "ies":
                return word[: -len(suffix)] + "y"
            return word[: -len(suffix)]
    return word


def tokenize(text):
    text = strip_accents(text.lower())
    words = re.findall(r"[a-z0-9]+", text)
    return [light_stem(w) for w in words if w not in STOP_WORDS]


# Generic question words that say little about the topic. They are ignored when
# the chatbot checks whether a question contains words it has never seen.
GENERIC_WORDS = set(
    """am im m s t let like best good nice great way use used using take find go goes going
    come came see make help someone something thing things really just have has had give
    list show able usual usually first new old one two whole free along near close around
    soon quickly quick early late arrive present possible right okay ok rijeka croatia
    croatian city morning evening night day week month year today tomorrow tonight weekend
    worth enough still yet again ever never always every each all both cheap cheaply
    expensive big small little lot lots don doesn didn isn aren wasn won hear back ask say
    happen happens""".split()
)


# Words that only name the place. A question made only of these words (after the
# stop words are removed), such as "Where is Rijeka?" or "Tell me about Rijeka",
# gets the city overview passage.
CITY_WORDS = {"rijeka", "croatia", "croatian", "city"}
OVERVIEW_TRIGGERS = {"where", "about", "what"}

# Two more short city questions that the search methods missed in the pilot
# test: "How do I get to Rijeka?" and "How expensive is it to live here?".
# Their important words ("get", "expensive") are so common that they are
# ignored, and "Rijeka" appears in most passages. A question made only of city
# words, the filler words below and one of these trigger words gets the
# passage marked with the matching "intent" in kb.json.
CITY_FILLER = {"live", "living", "life", "here", "stay", "staying"}
CITY_INTENTS = {
    "travel": {"get", "reach", "arrive", "travel", "come", "go"},
    "cost": {"expensive", "cheap", "cost", "costs", "afford", "affordable", "pricey"},
}


def char_ngrams(text, low=3, high=5):
    """Character n-grams inside each word, with a space marking the word edges."""
    text = strip_accents(text.lower())
    grams = []
    for word in re.findall(r"[a-z0-9]+", text):
        if word in STOP_WORDS:
            continue
        padded = f" {word} "
        for n in range(low, high + 1):
            grams.extend(padded[i:i + n] for i in range(len(padded) - n + 1))
    return grams


def load_kb(path=None):
    path = path or os.path.join(HERE, "kb.json")
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return data["sources"], data["entries"]


def with_bigrams(tokens):
    """Unigrams plus bigrams, as in TfidfVectorizer(ngram_range=(1, 2))."""
    return tokens + [" ".join(pair) for pair in zip(tokens, tokens[1:])]


class Retriever:
    def __init__(self, entries):
        self.entries = entries
        # The title is repeated in the indexed text so that it carries some weight.
        self.docs = [
            f"{e['title']}. {e['title']}. {e['text']}. {' '.join(e.get('keywords', []))}"
            for e in entries
        ]
        self.doc_tokens = [tokenize(d) for d in self.docs]
        self._build_bm25()
        self._build_tfidf()
        self._build_chars()

    # ---------------- BM25 ----------------
    def _build_bm25(self, k1=1.5, b=0.75, epsilon=0.25):
        self.k1, self.b = k1, b
        self.bm25_freqs = [Counter(t) for t in self.doc_tokens]
        self.doc_len = [len(t) for t in self.doc_tokens]
        self.n_docs = len(self.doc_tokens)
        self.avgdl = sum(self.doc_len) / self.n_docs
        df = Counter()
        for freqs in self.bm25_freqs:
            df.update(freqs.keys())
        self.bm25_idf, negative, idf_sum = {}, [], 0.0
        for word, n in df.items():
            idf = math.log(self.n_docs - n + 0.5) - math.log(n + 0.5)
            self.bm25_idf[word] = idf
            idf_sum += idf
            if idf < 0:
                negative.append(word)
        average_idf = idf_sum / len(self.bm25_idf)
        for word in negative:  # very common words get a small positive weight
            self.bm25_idf[word] = epsilon * average_idf

    def _bm25_scores(self, query):
        q = tokenize(query)
        scores = [0.0] * self.n_docs
        for term in q:
            idf = self.bm25_idf.get(term, 0.0)
            if idf == 0.0:
                continue
            for i, freqs in enumerate(self.bm25_freqs):
                f = freqs.get(term, 0)
                if f:
                    denom = f + self.k1 * (1 - self.b + self.b * self.doc_len[i] / self.avgdl)
                    scores[i] += idf * (f * (self.k1 + 1) / denom)
        return scores

    # ---------------- TF-IDF ----------------
    def _build_tfidf(self):
        grams = [with_bigrams(t) for t in self.doc_tokens]
        df = Counter()
        for g in grams:
            df.update(set(g))
        # smoothed idf, as in scikit-learn
        self.tfidf_idf = {w: math.log((1 + self.n_docs) / (1 + n)) + 1 for w, n in df.items()}
        self.tfidf_vectors = [self._vectorise(g) for g in grams]

    def _vectorise(self, grams):
        counts = Counter(g for g in grams if g in self.tfidf_idf)
        vec = {w: (1 + math.log(c)) * self.tfidf_idf[w] for w, c in counts.items()}
        norm = math.sqrt(sum(v * v for v in vec.values()))
        if norm == 0:
            return {}
        return {w: v / norm for w, v in vec.items()}

    def _tfidf_scores(self, query):
        qv = self._vectorise(with_bigrams(tokenize(query)))
        if not qv:
            return [0.0] * self.n_docs
        return [sum(w * dv.get(t, 0.0) for t, w in qv.items()) for dv in self.tfidf_vectors]

    # ---------------- character n-grams ----------------
    def _build_chars(self):
        grams = [char_ngrams(d) for d in self.docs]
        df = Counter()
        for g in grams:
            df.update(set(g))
        self.char_idf = {w: math.log((1 + self.n_docs) / (1 + n)) + 1 for w, n in df.items()}
        self.char_vectors = [self._char_vector(g) for g in grams]

    def _char_vector(self, grams):
        counts = Counter(g for g in grams if g in self.char_idf)
        vec = {w: (1 + math.log(c)) * self.char_idf[w] for w, c in counts.items()}
        norm = math.sqrt(sum(v * v for v in vec.values()))
        return {w: v / norm for w, v in vec.items()} if norm else {}

    def _char_scores(self, query):
        qv = self._char_vector(char_ngrams(query))
        if not qv:
            return [0.0] * self.n_docs
        return [sum(w * dv.get(t, 0.0) for t, w in qv.items()) for dv in self.char_vectors]

    # ---------------- unknown words ----------------
    def unknown_words(self, query):
        """Words of the question that never appear in the knowledge base.

        If the best passage scores above the threshold but the question also
        contains such words (for example "password" or "database"), the passage
        is probably only about a related topic, so the chatbot answers with a
        warning instead of a confident answer.
        """
        words = []
        for raw in re.findall(r"[a-z0-9]+", strip_accents(query.lower())):
            if raw in STOP_WORDS or raw in GENERIC_WORDS or raw.isdigit():
                continue
            stem = light_stem(raw)
            if stem in GENERIC_WORDS or stem in self.bm25_idf:
                continue
            if raw not in words:
                words.append(raw)
        return words

    # ---------------- decision rules ----------------
    def content_words(self, query):
        """Stemmed words of the question that carry the topic."""
        generic = {light_stem(w) for w in GENERIC_WORDS}
        return [t for t in tokenize(query) if t not in generic and t not in CITY_WORDS]

    def is_overview_question(self, query):
        raw = set(re.findall(r"[a-z0-9]+", strip_accents(query.lower())))
        tokens = tokenize(query)
        return bool(tokens) and set(tokens) <= CITY_WORDS and bool(raw & OVERVIEW_TRIGGERS)

    def city_intent(self, query):
        """Return "travel" or "cost" for a short city question, otherwise None."""
        raw = set(re.findall(r"[a-z0-9]+", strip_accents(query.lower())))
        rest = set(tokenize(query)) - CITY_WORDS - {light_stem(w) for w in CITY_FILLER}
        for intent, triggers in CITY_INTENTS.items():
            stems = {light_stem(w) for w in triggers}
            if raw & triggers and rest <= stems | triggers:
                return intent
        return None

    def full_match(self, query, index):
        """True if every topic word of the question appears in passage `index`."""
        words = self.content_words(query)
        return bool(words) and set(words) <= set(self.doc_tokens[index])

    def decide(self, query, method, threshold, k=3):
        """Return (decision, results, unknown_words).

        decision is "answer", "warning" or "refuse"; results are the top k
        (entry, score) pairs, with the shown passage first.
          1. A question that only names the city gets the overview passage, and
             a short city question about travel or cost gets the passage
             marked with that intent.
          2. Score >= threshold: answer, or warning if the question has words
             that never appear in the knowledge base.
          3. Score < threshold: a short question can still be answered if it
             has no unknown words and every topic word is in the best passage.
             Otherwise the chatbot refuses.
        """
        unknown = self.unknown_words(query)
        results = self.search(query, method=method, k=k)
        if self.is_overview_question(query):
            overview = [e for e in self.entries if e.get("overview")]
            if overview:
                rest = [r for r in results if r[0]["id"] != overview[0]["id"]]
                return "answer", [(overview[0], float("nan"))] + rest[:k - 1], unknown
        intent = self.city_intent(query)
        if intent:
            marked = [e for e in self.entries if e.get("intent") == intent]
            if marked:
                rest = [r for r in results if r[0]["id"] != marked[0]["id"]]
                return "answer", [(marked[0], float("nan"))] + rest[:k - 1], unknown
        best, score = results[0]
        if score >= threshold:
            return ("warning" if unknown else "answer"), results, unknown
        index = self.entries.index(best)
        if not unknown and self.full_match(query, index):
            return "answer", results, unknown
        return "refuse", results, unknown

    # ---------------- public ----------------
    def scores(self, query, method):
        if method == "bm25":
            return self._bm25_scores(query)
        if method == "tfidf":
            return self._tfidf_scores(query)
        if method == "chars":
            return self._char_scores(query)
        raise ValueError("method must be 'bm25', 'tfidf' or 'chars'")

    def search(self, query, method="bm25", k=3):
        s = self.scores(query, method)
        order = sorted(range(len(s)), key=lambda i: -s[i])[:k]  # ties keep KB order
        return [(self.entries[i], float(s[i])) for i in order]
