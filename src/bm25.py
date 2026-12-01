"""Keyword (BM25) index over provisions, for hybrid retrieval.

The multilingual embedding model is good at meaning but weak at exact legal
terms ("anticipatory bail", "public information officer", "deficiency").
BM25 over each provision's heading and official text catches those. Results
are fused with semantic search by reciprocal rank in `ProvisionRetriever`.
Built in memory from the provision store at startup (~1,700 provisions, <1 s).
"""

import math
import re
from collections import Counter, defaultdict
from typing import Dict, Iterable, List, Tuple

_TOKEN = re.compile(r"[a-z0-9]+|[ऀ-ॿ]+")
STOPWORDS = {
    "the", "of", "and", "or", "to", "in", "a", "an", "be", "by", "is", "for", "on", "as", "any", "such",
    "shall", "may", "which", "that", "with", "under", "this", "it", "he", "his", "her", "she", "has",
    "have", "was", "were", "who", "from", "at", "not", "no", "all", "other", "section", "act", "i", "my",
    "me", "we", "our", "you", "your", "what", "can", "do", "did", "does", "will", "should", "if", "there",
    "they", "them", "their", "been", "so", "but", "about", "how", "am", "are", "also", "into", "out",
}


def _stem(token: str) -> str:
    """Tiny English suffix stripper: 'arrested'/'arrests' -> 'arrest'."""
    if not token.isascii() or len(token) <= 4:
        return token
    for suffix in ("ations", "ation", "ments", "ment", "ings", "ing", "ies", "ed", "es", "s"):
        if token.endswith(suffix) and len(token) - len(suffix) >= 4:
            return token[: -len(suffix)] + ("y" if suffix == "ies" else "")
    return token


def tokenize(text: str) -> List[str]:
    return [_stem(t) for t in _TOKEN.findall((text or "").lower()) if t not in STOPWORDS and len(t) > 1]


class BM25Index:
    def __init__(self, documents: Iterable[Tuple[str, str, str]], k1: float = 1.4, b: float = 0.75,
                 heading_weight: int = 3):
        """`documents` are (key, heading, body) triples; heading terms count `heading_weight` times."""
        self.k1, self.b = k1, b
        self.keys: List[str] = []
        self.term_freqs: List[Counter] = []
        self.lengths: List[int] = []
        df: Dict[str, int] = defaultdict(int)
        for key, heading, body in documents:
            tokens = tokenize(heading) * heading_weight + tokenize(body)
            counts = Counter(tokens)
            self.keys.append(key)
            self.term_freqs.append(counts)
            self.lengths.append(len(tokens))
            for term in counts:
                df[term] += 1
        n = len(self.keys) or 1
        self.avg_length = (sum(self.lengths) / n) if self.lengths else 1.0
        self.idf = {term: math.log(1 + (n - freq + 0.5) / (freq + 0.5)) for term, freq in df.items()}
        self.postings: Dict[str, List[int]] = defaultdict(list)
        for index, counts in enumerate(self.term_freqs):
            for term in counts:
                self.postings[term].append(index)

    @classmethod
    def from_store(cls, store) -> "BM25Index":
        return cls((p.key, p.heading, p.text) for p in store.all() if p.status != "omitted")

    def search(self, query: str, k: int = 20) -> List[Tuple[str, float]]:
        terms = set(tokenize(query))
        scores: Dict[int, float] = defaultdict(float)
        for term in terms:
            idf = self.idf.get(term)
            if idf is None:
                continue
            for index in self.postings[term]:
                tf = self.term_freqs[index][term]
                norm = self.k1 * (1 - self.b + self.b * self.lengths[index] / self.avg_length)
                scores[index] += idf * tf * (self.k1 + 1) / (tf + norm)
        ranked = sorted(scores.items(), key=lambda item: -item[1])[:k]
        return [(self.keys[index], score) for index, score in ranked]
