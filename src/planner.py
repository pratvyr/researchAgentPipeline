"""Query planning: turn one question into a few focused sub-queries.

A real research agent would ask an LLM for this. Here it's rule-based
on purpose - deterministic, testable, and honestly it covers the
shapes of question I actually ask: "X vs Y", "X and Y", and plain
single-topic questions, which get an overview sub-query plus a
limitations/pitfalls angle.
"""
import re
from dataclasses import dataclass, field

from .textutil import keywords

# tiny synonym map so "mic" finds documents that say "microphone" etc.
SYNONYMS = {
    "mic": ["microphone", "audio"],
    "display": ["oled", "screen"],
    "screen": ["oled", "display"],
    "battery": ["power", "sleep"],
    "wireless": ["wifi", "mqtt", "radio"],
    "spectrum": ["fft", "frequency"],
}

ANGLES = ["overview", "limitations and pitfalls"]


@dataclass
class Plan:
    question: str
    sub_queries: list = field(default_factory=list)
    terms: list = field(default_factory=list)


def expand_terms(terms):
    expanded = list(terms)
    for term in terms:
        for syn in SYNONYMS.get(term, []):
            if syn not in expanded:
                expanded.append(syn)
    return expanded


def plan_query(question, max_sub_queries=4):
    if not question or not question.strip():
        raise ValueError("question must not be empty")
    if max_sub_queries <= 0:
        raise ValueError("max_sub_queries must be positive")
    question = question.strip()
    terms = keywords(question)
    if not terms:
        raise ValueError(f"no searchable terms in {question!r}")

    sub_queries = []
    # "X vs Y" / "X versus Y" -> research both sides separately
    vs = re.split(r"\b(?:vs\.?|versus)\b", question.lower())
    if len(vs) == 2 and all(keywords(part) for part in vs):
        sub_queries = [" ".join(keywords(part)) for part in vs]
    else:
        # "X and Y" with enough words on both sides -> two topics
        parts = re.split(r"\band\b", question.lower())
        topic_parts = [p for p in parts if len(keywords(p)) >= 2]
        if len(topic_parts) >= 2:
            sub_queries = [" ".join(keywords(p)) for p in topic_parts[:3]]
    if not sub_queries:
        base = " ".join(terms)
        sub_queries = [base] + [f"{base} {angle}" for angle in ANGLES[1:]]

    # dedupe, keep order, cap
    seen, unique = set(), []
    for sq in sub_queries:
        if sq not in seen:
            seen.add(sq)
            unique.append(sq)
    return Plan(question=question,
                sub_queries=unique[:max_sub_queries],
                terms=expand_terms(terms))
