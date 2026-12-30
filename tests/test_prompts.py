import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import unittest

from src.detect.prompts import parse_model_json


class TestPrompts(unittest.TestCase):
    def test_plain_json(self):
        self.assertEqual(parse_model_json('{"categories": []}'), {"categories": []})

    def test_markdown_codeblock(self):
        raw = '```json\n{"categories": [{"id": "violence", "severity": "low"}]}\n```'
        self.assertEqual(parse_model_json(raw)["categories"][0]["id"], "violence")

    def test_surrounding_text(self):
        raw = '结论如下：{"categories": [{"id": "sexual", "severity": "high"}]} 谢谢'
        self.assertEqual(parse_model_json(raw)["categories"][0]["severity"], "high")

    def test_garbage(self):
        self.assertEqual(parse_model_json("没有 json"), {})


if __name__ == "__main__":
    unittest.main()
