import unittest

from src.planner import expand_terms, plan_query
from src.textutil import jaccard, keywords, split_sentences


class TestPlanner(unittest.TestCase):
    def test_single_topic_gets_angles(self):
        plan = plan_query("how does I2C work")
        self.assertGreaterEqual(len(plan.sub_queries), 2)
        self.assertIn("i2c", plan.sub_queries[0])

    def test_vs_question_splits_both_sides(self):
        plan = plan_query("MQTT vs I2C for sensors")
        self.assertEqual(len(plan.sub_queries), 2)
        self.assertIn("mqtt", plan.sub_queries[0])
        self.assertIn("i2c", plan.sub_queries[1])

    def test_and_question_splits_topics(self):
        plan = plan_query("ESP32 ADC noise and OLED framebuffer size")
        self.assertGreaterEqual(len(plan.sub_queries), 2)

    def test_empty_question_raises(self):
        with self.assertRaises(ValueError):
            plan_query("   ")
        with self.assertRaises(ValueError):
            plan_query("how does it work")   # only stopwords

    def test_synonym_expansion(self):
        terms = expand_terms(["mic", "spectrum"])
        self.assertIn("microphone", terms)
        self.assertIn("fft", terms)

    def test_sub_query_cap(self):
        plan = plan_query("esp32 adc", max_sub_queries=2)
        self.assertLessEqual(len(plan.sub_queries), 2)
        with self.assertRaises(ValueError):
            plan_query("esp32", max_sub_queries=0)


class TestTextUtil(unittest.TestCase):
    def test_keywords_drop_stopwords_and_dupes(self):
        self.assertEqual(keywords("the FFT and the fft bin"),
                         ["fft", "bin"])

    def test_split_sentences(self):
        self.assertEqual(split_sentences("One. Two? Three!"),
                         ["One.", "Two?", "Three!"])

    def test_jaccard(self):
        self.assertEqual(jaccard(["a", "b"], ["a", "b"]), 1.0)
        self.assertEqual(jaccard(["a"], ["b"]), 0.0)
        self.assertAlmostEqual(jaccard(["a", "b"], ["b", "c"]), 1 / 3)


if __name__ == "__main__":
    unittest.main()
