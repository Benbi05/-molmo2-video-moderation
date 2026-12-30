import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import unittest

from src.preprocess.segmenter import segment


class TestSegmenter(unittest.TestCase):
    def test_empty_duration(self):
        ws = segment(0, 60)
        self.assertEqual(len(ws), 1)

    def test_exact_split(self):
        ws = segment(120, 60)
        self.assertEqual([(w.start, w.end) for w in ws], [(0.0, 60.0), (60.0, 120.0)])

    def test_partial_last(self):
        ws = segment(100, 60)
        self.assertEqual([(w.start, w.end) for w in ws], [(0.0, 60.0), (60.0, 100.0)])


if __name__ == "__main__":
    unittest.main()
