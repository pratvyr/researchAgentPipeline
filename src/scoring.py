"""Source scoring and deduplication.

Raw search score says "matches the words". For a report I also want
"is this source any good" (authority) and "have I already got this
exact text from somewhere else" (dedupe). The corpus deliberately
contains a near-duplicate FFT document to prove dedupe works.
"""
from dataclasses import dataclass

from .textutil import jaccard, tokenize


@dataclass
class ScoredSource:
    document: object
    relevance: float      # normalised 0..1 against the best hit
    final_score: float
    matched_terms: list
    label: str = ""       # S1, S2, ... assigned after ranking


def dedupe_hits(hits, similarity_threshold=0.85):
    """Keep the first (best) of any near-duplicate cluster."""
    if not 0.0 <= similarity_threshold <= 1.0:
        raise ValueError("similarity_threshold must be in [0, 1]")
    kept, kept_tokens = [], []
    for hit in hits:
        tokens = tokenize(hit.document.text)
        if any(jaccard(tokens, other) >= similarity_threshold
               for other in kept_tokens):
            continue
        kept.append(hit)
        kept_tokens.append(tokens)
    return kept


def score_sources(hits, authority_weight=0.3, max_sources=5):
    """Blend normalised relevance with authority, rank, label S1..Sn."""
    if not 0.0 <= authority_weight <= 1.0:
        raise ValueError("authority_weight must be in [0, 1]")
    if max_sources <= 0:
        raise ValueError("max_sources must be positive")
    if not hits:
        return []
    best = max(h.score for h in hits) or 1.0
    scored = []
    for hit in hits:
        relevance = hit.score / best
        final = ((1 - authority_weight) * relevance
                 + authority_weight * hit.document.authority)
        scored.append(ScoredSource(hit.document, relevance, final,
                                   hit.matched_terms))
    scored.sort(key=lambda s: s.final_score, reverse=True)
    scored = scored[:max_sources]
    for i, source in enumerate(scored, start=1):
        source.label = f"S{i}"
    return scored
