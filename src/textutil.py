"""Small text helpers shared by planner, search and synthesis."""
import re

STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "how", "what", "why",
    "when", "does", "do", "can", "i", "you", "it", "of", "on", "in",
    "to", "for", "and", "or", "with", "vs", "versus", "about", "me",
    "tell", "explain", "should", "would", "my", "this", "that",
    "work", "works", "working",
}

_TOKEN = re.compile(r"[a-z0-9][a-z0-9+\-]*")


def tokenize(text):
    return _TOKEN.findall(text.lower())


def keywords(text):
    """Content words, order preserved, duplicates removed."""
    seen, out = set(), []
    for tok in tokenize(text):
        if tok not in STOPWORDS and tok not in seen:
            seen.add(tok)
            out.append(tok)
    return out


def split_sentences(text):
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p.strip() for p in parts if p.strip()]


def jaccard(a_tokens, b_tokens):
    a, b = set(a_tokens), set(b_tokens)
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)
