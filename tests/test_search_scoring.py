import unittest

from src.corpus import CORPUS, Document
from src.scoring import dedupe_hits, score_sources
from src.search import MockSearchBackend


class TestSearch(unittest.TestCase):
    def setUp(self):
        self.backend = MockSearchBackend(CORPUS)

    def test_relevant_doc_ranks_first(self):
        hits = self.backend.search("I2C pull-up resistors clock")
        self.assertTrue(hits)
        self.assertEqual(hits[0].document.doc_id, "i2c-bus")

    def test_no_match_returns_empty(self):
        self.assertEqual(self.backend.search("quantum chromodynamics"), [])

    def test_stopword_only_query_returns_empty(self):
        self.assertEqual(self.backend.search("how does it"), [])

    def test_k_limit_and_validation(self):
        self.assertLessEqual(len(self.backend.search("esp32", k=2)), 2)
        with self.assertRaises(ValueError):
            self.backend.search("esp32", k=0)

    def test_empty_corpus_and_dupe_ids_raise(self):
        with self.assertRaises(ValueError):
            MockSearchBackend([])
        doc = Document("x", "T", "some text here")
        with self.assertRaises(ValueError):
            MockSearchBackend([doc, doc])

    def test_document_validation(self):
        with self.assertRaises(ValueError):
            Document("", "T", "text")
        with self.assertRaises(ValueError):
            Document("x", "T", "text", authority=2.0)


class TestScoring(unittest.TestCase):
    def setUp(self):
        self.backend = MockSearchBackend(CORPUS)

    def test_dedupe_removes_near_duplicate(self):
        hits = self.backend.search("FFT frequency resolution window",
                                   k=10)
        ids = [h.document.doc_id for h in hits]
        self.assertIn("fft-intro", ids)
        deduped = dedupe_hits(hits)
        deduped_ids = [h.document.doc_id for h in deduped]
        # the copy must not survive alongside the original
        self.assertFalse("fft-intro" in deduped_ids
                         and "fft-intro-copy" in deduped_ids)

    def test_dedupe_threshold_validation(self):
        with self.assertRaises(ValueError):
            dedupe_hits([], similarity_threshold=1.5)

    def test_score_sources_labels_and_order(self):
        hits = dedupe_hits(self.backend.search("esp32 adc wifi"))
        sources = score_sources(hits, max_sources=3)
        self.assertLessEqual(len(sources), 3)
        self.assertEqual([s.label for s in sources],
                         [f"S{i+1}" for i in range(len(sources))])
        scores = [s.final_score for s in sources]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_authority_breaks_ties(self):
        low = Document("low", "alpha", "alpha beta gamma", authority=0.1)
        high = Document("high", "alpha", "alpha beta gamma", authority=0.9)
        backend = MockSearchBackend([low, high])
        # identical text -> identical relevance -> authority decides;
        # dedupe is skipped here on purpose
        sources = score_sources(backend.search("alpha"))
        self.assertEqual(sources[0].document.doc_id, "high")

    def test_empty_hits_score_empty(self):
        self.assertEqual(score_sources([]), [])


if __name__ == "__main__":
    unittest.main()
