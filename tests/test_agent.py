import re
import unittest

from src.agent import ResearchAgent
from src.llm import MockLLM
from src.synthesis import synthesise


class TestAgent(unittest.TestCase):
    def setUp(self):
        self.agent = ResearchAgent()

    def test_end_to_end_report_has_citations(self):
        result = self.agent.research("how does I2C work on ESP32")
        report = result.report
        self.assertTrue(report.sources)
        self.assertTrue(report.findings)
        labels = {s.label for s in report.sources}
        for sentence, label in report.findings:
            self.assertIn(label, labels)
        rendered = report.render()
        self.assertIn("## Sources", rendered)
        # every finding line carries a citation tag
        findings_section = rendered.split("## Sources")[0]
        finding_lines = [ln for ln in findings_section.splitlines()
                         if ln.startswith("- ") and "[S" in ln]
        self.assertEqual(len(finding_lines), len(report.findings))

    def test_findings_are_verbatim_from_sources(self):
        result = self.agent.research("FFT spectrum frequency resolution")
        texts = {s.label: s.document.text for s in result.report.sources}
        for sentence, label in result.report.findings:
            self.assertIn(sentence, texts[label])

    def test_unknown_topic_reports_no_findings(self):
        result = self.agent.research("quantum chromodynamics lattice")
        self.assertEqual(result.report.findings, [])
        self.assertIn("No sources matched", result.report.render())

    def test_empty_question_raises(self):
        with self.assertRaises(ValueError):
            self.agent.research("")

    def test_trace_covers_each_stage(self):
        result = self.agent.research("MQTT telemetry quality of service")
        joined = "\n".join(result.trace)
        for stage in ("plan:", "search", "dedupe:", "ranked:",
                      "synthesis:"):
            self.assertIn(stage, joined)

    def test_duplicate_source_never_cited_twice(self):
        result = self.agent.research("FFT window leakage bins")
        ids = [s.document.doc_id for s in result.report.sources]
        self.assertFalse("fft-intro" in ids and "fft-intro-copy" in ids)


class TestMockLLM(unittest.TestCase):
    def test_complete_and_validation(self):
        llm = MockLLM()
        self.assertIn("hello", llm.complete("hello"))
        with self.assertRaises(ValueError):
            llm.complete("  ")

    def test_best_sentence(self):
        llm = MockLLM()
        text = "Cats sleep a lot. FFT bins resolve frequency. Dogs bark."
        best = llm.best_sentence(text, ["fft", "frequency"])
        self.assertIn("FFT", best)
        self.assertIsNone(llm.best_sentence(text, ["quantum"]))

    def test_synthesise_no_sources(self):
        report = synthesise("anything", [], MockLLM(), ["anything"])
        self.assertEqual(report.findings, [])
        self.assertTrue(re.search(r"No sources", report.render()))


if __name__ == "__main__":
    unittest.main()
