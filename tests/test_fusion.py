import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import unittest

from src.detect.schemas import CategoryVerdict, Evidence, WindowVerdict
from src.fuse.fusion import fuse

CATS = [
    {"id": "violence", "name": "暴力", "type": "graded", "levels": ["none", "low", "medium", "high"]},
    {"id": "sexual", "name": "色情/淫秽", "type": "graded", "levels": ["none", "low", "medium", "high"]},
]


class TestFusion(unittest.TestCase):
    def test_takes_max_severity(self):
        windows = [
            WindowVerdict(0.0, 60.0, [CategoryVerdict("violence", "暴力", "low", 0.9)]),
            WindowVerdict(60.0, 120.0, [CategoryVerdict("violence", "暴力", "high", 0.9)]),
        ]
        out = fuse(windows, [], CATS, 0.3, 3)
        self.assertEqual(out[0].category, "violence")
        self.assertEqual(out[0].severity, "high")

    def test_merges_text_branch(self):
        windows = [WindowVerdict(0.0, 60.0, [CategoryVerdict("sexual", "色情/淫秽", "none", 0.9)])]
        text = [CategoryVerdict("sexual", "色情/淫秽", "medium", 0.8, [Evidence(0.0, "命中")])]
        out = fuse(windows, text, CATS, 0.3, 3)
        self.assertEqual(out[0].severity, "medium")
        self.assertEqual(len(out[0].evidence), 1)


if __name__ == "__main__":
    unittest.main()
