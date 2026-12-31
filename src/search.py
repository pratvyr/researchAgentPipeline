"""Mock search backend: TF-IDF-ish scoring over an in-memory corpus.

No network, no scraping - the corpus is supplied by the caller.
The interface (search(query, k) -> [Hit]) is the seam where a real
search API would slot in later.
"""
import math
from collections import Counter
from dataclasses import dataclass

from .textutil import keywords, tokenize


@dataclass
class Hit:
    document: object
    score: float
    matched_terms: list


class MockSearchBackend:
    def __init__(self, documents):
        docs = list(documents)
        if not docs:
            raise ValueError("corpus must not be empty")
        ids = [d.doc_id for d in docs]
        if len(set(ids)) != len(ids):
            raise ValueError("document ids must be unique")
        self.documents = docs
        self._term_counts = []
        doc_freq = Counter()
        for doc in docs:
            counts = Counter(tokenize(doc.title + " " + doc.text))
            self._term_counts.append(counts)
            for term in counts:
                doc_freq[term] += 1
        n = len(docs)
        self._idf = {t: math.log((n + 1) / (df + 1)) + 1.0
                     for t, df in doc_freq.items()}

    def search(self, query, k=5):
        if k <= 0:
            raise ValueError("k must be positive")
        terms = keywords(query)
        if not terms:
            return []
        hits = []
        for doc, counts in zip(self.documents, self._term_counts):
            score, matched = 0.0, []
            title_terms = set(tokenize(doc.title))
            for term in terms:
                tf = counts.get(term, 0)
                if tf:
                    matched.append(term)
                    score += (1 + math.log(tf)) * self._idf.get(term, 1.0)
                    if term in title_terms:
                        score += 0.5 * self._idf.get(term, 1.0)
            if score > 0:
                # reward covering more of the query, not just repeating
                # one term a lot
                score *= 0.5 + 0.5 * len(matched) / len(terms)
                hits.append(Hit(doc, score, matched))
        hits.sort(key=lambda h: h.score, reverse=True)
        return hits[:k]
