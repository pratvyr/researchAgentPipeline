"""Mock LLM.

Stands in for a real model call so the pipeline runs offline and
deterministically. It does extractive things only - pick the most
on-topic sentence, stitch an intro from the question - and it never
invents facts, which is exactly the property I want from the real
thing too. Swap `complete()` for an API call later; keep the
interface.
"""
from .textutil import keywords, split_sentences


class MockLLM:
    def __init__(self, name="mock-llm-v1"):
        self.name = name
        self.calls = 0

    def complete(self, prompt):
        if not prompt or not prompt.strip():
            raise ValueError("prompt must not be empty")
        self.calls += 1
        return f"[{self.name}] {prompt.strip()}"

    def intro(self, question, num_sources):
        if num_sources <= 0:
            raise ValueError("num_sources must be positive")
        self.calls += 1
        return (f"Here is what {num_sources} source(s) from the local "
                f"corpus say about: {question.rstrip('?')}.")

    def best_sentence(self, text, terms):
        """Most query-relevant sentence in `text`, or None."""
        sentences = split_sentences(text)
        if not sentences:
            return None
        term_set = set(terms)

        def score(sentence):
            words = set(keywords(sentence))
            return len(words & term_set)

        best = max(sentences, key=score)
        return best if score(best) > 0 else None
