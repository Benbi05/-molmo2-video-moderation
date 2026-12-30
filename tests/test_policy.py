import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import unittest

from src.detect.schemas import CategoryVerdict
from src.policy.policy import decide

POLICY = {
    "action_priority": ["block", "review", "pass"],
    "rules": [
        {"category": "sexual", "min_severity": "medium", "action": "block"},
        {"category": "sexual", "min_severity": "low", "action": "review"},
        {"category": "violence", "min_severity": "high", "action": "block"},
        {"category": "violence", "min_severity": "medium", "action": "review"},
        {"category": "hate_speech", "min_severity": "low", "action": "block"},
    ],
}


class TestPolicy(unittest.TestCase):
    def test_pass(self):
        self.assertEqual(decide([], POLICY), "pass")

    def test_block(self):
        v = [CategoryVerdict("hate_speech", "仇恨言论", "low", 0.8)]
        self.assertEqual(decide(v, POLICY), "block")

    def test_review(self):
        v = [CategoryVerdict("violence", "暴力", "medium", 0.8)]
        self.assertEqual(decide(v, POLICY), "review")

    def test_priority_block_beats_review(self):
        v = [
            CategoryVerdict("violence", "暴力", "medium", 0.8),
            CategoryVerdict("sexual", "色情/淫秽", "high", 0.9),
        ]
        self.assertEqual(decide(v, POLICY), "block")


if __name__ == "__main__":
    unittest.main()
