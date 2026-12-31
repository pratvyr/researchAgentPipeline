"""Extractive synthesis with citations.

Every factual sentence in the report is copied from a source and
tagged with its label like [S1]. No sentence, no claim - if the
corpus doesn't cover something, the report says so instead of
hallucinating, which is the whole point of building it this way.
"""
from dataclasses import dataclass, field

from .textutil import keywords, split_sentences


@dataclass
class Report:
    question: str
    intro: str
    findings: list = field(default_factory=list)   # (sentence, label)
    sources: list = field(default_factory=list)    # ScoredSource list

    def render(self):
        lines = [f"# {self.question}", "", self.intro, "", "## Findings"]
        if self.findings:
            for sentence, label in self.findings:
                lines.append(f"- {sentence} [{label}]")
        else:
            lines.append("- No relevant material found in the corpus.")
        lines += ["", "## Sources"]
        for s in self.sources:
            doc = s.document
            lines.append(
                f"- [{s.label}] {doc.title} ({doc.source}, {doc.year}) "
                f"- score {s.final_score:.2f}, "
                f"matched: {', '.join(s.matched_terms) or 'none'}")
        return "\n".join(lines)


def synthesise(question, sources, llm, terms, max_findings=6,
               per_source=2):
    if max_findings <= 0 or per_source <= 0:
        raise ValueError("finding limits must be positive")
    if not sources:
        return Report(question=question,
                      intro="No sources matched, so there is nothing "
                            "to synthesise. Try different terms.",
                      findings=[], sources=[])
    term_set = set(terms)
    candidates = []   # (score, source_rank, sentence, label)
    for rank, source in enumerate(sources):
        picked = 0
        scored_sentences = []
        for sentence in split_sentences(source.document.text):
            overlap = len(set(keywords(sentence)) & term_set)
            if overlap:
                scored_sentences.append((overlap, sentence))
        scored_sentences.sort(key=lambda x: x[0], reverse=True)
        for overlap, sentence in scored_sentences:
            if picked >= per_source:
                break
            candidates.append((overlap * source.final_score, rank,
                               sentence, source.label))
            picked += 1

    candidates.sort(key=lambda c: (-c[0], c[1]))
    findings, seen = [], set()
    for _, _, sentence, label in candidates:
        if sentence in seen:
            continue
        seen.add(sentence)
        findings.append((sentence, label))
        if len(findings) >= max_findings:
            break
    # present findings grouped by source order, reads less randomly
    order = {s.label: i for i, s in enumerate(sources)}
    findings.sort(key=lambda f: order[f[1]])

    return Report(question=question,
                  intro=llm.intro(question, len(sources)),
                  findings=findings, sources=sources)
