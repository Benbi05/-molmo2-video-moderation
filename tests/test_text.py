import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import unittest

from src.config import DATASET_DIR, get_taxonomy
from src.detect.text import SensitiveWordFilter, TextModerationDetector


class TestText(unittest.TestCase):
    def setUp(self):
        self.detector = TextModerationDetector(
            SensitiveWordFilter(DATASET_DIR / "words" / "sensitive_words.csv"),
            get_taxonomy()["categories"],
        )

    def test_hate_speech(self):
        verdicts, _ = self.detector.detect("你们都是废物，滚出去", "text")
        cats = {v.category: v for v in verdicts}
        self.assertIn("hate_speech", cats)
        self.assertEqual(cats["hate_speech"].severity, "low")

    def test_sexual_high(self):
        verdicts, _ = self.detector.detect("看看这些裸照", "text")
        cats = {v.category: v for v in verdicts}
        self.assertIn("sexual", cats)
        self.assertEqual(cats["sexual"].severity, "high")

    def test_clean(self):
        verdicts, _ = self.detector.detect("今天天气不错，我们出去走走", "text")
        self.assertEqual(verdicts, [])


if __name__ == "__main__":
    unittest.main()
