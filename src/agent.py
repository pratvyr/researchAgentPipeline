"""The pipeline itself: plan -> search -> dedupe/score -> synthesise.

Each step appends to a trace so you can see what the agent did and
where a bad report went wrong. That trace turned out to be the most
useful debugging tool in the whole project.
"""
from dataclasses import dataclass, field

from .corpus import CORPUS
from .llm import MockLLM
from .planner import plan_query
from .scoring import dedupe_hits, score_sources
from .search import MockSearchBackend
from .synthesis import synthesise


@dataclass
class AgentResult:
    report: object
    plan: object
    trace: list = field(default_factory=list)


class ResearchAgent:
    def __init__(self, documents=None, llm=None, hits_per_query=5,
                 max_sources=5):
        self.backend = MockSearchBackend(
            CORPUS if documents is None else documents)
        self.llm = llm or MockLLM()
        self.hits_per_query = hits_per_query
        self.max_sources = max_sources

    def research(self, question):
        trace = []
        plan = plan_query(question)          # raises on empty question
        trace.append(f"plan: {len(plan.sub_queries)} sub-queries "
                     f"{plan.sub_queries}")
        trace.append(f"terms (with synonyms): {plan.terms}")

        # search every sub-query, keep each doc's best hit
        best_by_doc = {}
        for sub in plan.sub_queries:
            hits = self.backend.search(sub, k=self.hits_per_query)
            # a hit must match an actual question term, not just an
            # angle word like "pitfalls" added by the planner
            hits = [h for h in hits
                    if set(h.matched_terms) & set(plan.terms)]
            trace.append(f"search {sub!r}: {len(hits)} hit(s)")
            for hit in hits:
                current = best_by_doc.get(hit.document.doc_id)
                if current is None or hit.score > current.score:
                    # keep matched terms from the strongest hit, but
                    # remember terms matched anywhere for the report
                    if current is not None:
                        hit.matched_terms = sorted(
                            set(hit.matched_terms) | set(current.matched_terms))
                    best_by_doc[hit.document.doc_id] = hit
                else:
                    current.matched_terms = sorted(
                        set(current.matched_terms) | set(hit.matched_terms))

        hits = sorted(best_by_doc.values(), key=lambda h: h.score,
                      reverse=True)
        deduped = dedupe_hits(hits)
        trace.append(f"dedupe: {len(hits)} -> {len(deduped)} unique "
                     "source(s)")
        sources = score_sources(deduped, max_sources=self.max_sources)
        trace.append("ranked: " + ", ".join(
            f"{s.label}={s.document.doc_id}({s.final_score:.2f})"
            for s in sources) or "ranked: none")

        report = synthesise(question.strip(), sources, self.llm,
                            plan.terms)
        trace.append(f"synthesis: {len(report.findings)} cited "
                     "finding(s)")
        return AgentResult(report=report, plan=plan, trace=trace)
