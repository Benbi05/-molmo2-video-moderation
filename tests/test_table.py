import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from openpyxl import load_workbook

from src.detect.schemas import CategoryVerdict, Evidence, Report
from src.report.table import save_table


class TestTable(unittest.TestCase):
    def test_single_report_xlsx(self):
        rep = Report(
            video="v.mp4",
            duration=12.3,
            action="block",
            window_count=1,
            categories=[
                CategoryVerdict(
                    "violence", "暴力", "high", 0.95,
                    [Evidence(0.0, "拳击比赛进行中"), Evidence(0.5, "两名选手对打")],
                )
            ],
            text_matches=[{"category": "sexual", "word": "裸照", "severity": "high"}],
        )
        with tempfile.TemporaryDirectory() as d:
            out = save_table(rep, Path(d) / "r.xlsx")
            self.assertTrue(out.exists())
            wb = load_workbook(out)
            self.assertEqual(wb.sheetnames, ["审核结论", "类别判定明细", "敏感词命中", "文本内容"])

            ws = wb["审核结论"]
            self.assertEqual(ws.cell(row=4, column=2).value, "v.mp4")
            self.assertEqual(ws.cell(row=4, column=5).value, "拦截")
            self.assertEqual(ws.cell(row=4, column=6).value, "暴力(high)")
            self.assertEqual(ws.cell(row=4, column=7).value, "high")

            ws2 = wb["类别判定明细"]
            rows = list(ws2.iter_rows(min_row=4, values_only=True))
            from src.config import get_categories
            self.assertEqual(len(rows), len(get_categories()))  # 每类逐项列出
            by_id = {r[1]: r for r in rows}
            self.assertEqual(by_id["violence"][3], "high")
            self.assertEqual(by_id["violence"][5], "0, 0.5")
            self.assertIn("拳击比赛进行中", by_id["violence"][6])
            self.assertEqual(by_id["sexual"][3], "none")

            ws3 = wb["敏感词命中"]
            self.assertEqual(ws3.cell(row=4, column=3).value, "裸照")

    def test_batch_and_empty_words(self):
        reps = [
            Report(video="a.mp4", duration=5.0, action="pass", window_count=1),
            Report(video="b.mp4", duration=7.0, action="review", window_count=1,
                   categories=[CategoryVerdict("violence", "暴力", "medium", 0.9)]),
        ]
        with tempfile.TemporaryDirectory() as d:
            out = save_table(reps, Path(d) / "batch.xlsx")
            wb = load_workbook(out)
            ws = wb["审核结论"]
            self.assertEqual(ws.max_row, 5)  # 标题 + 副标题 + 表头 + 2 行
            self.assertEqual(ws.cell(row=4, column=5).value, "通过")
            self.assertEqual(ws.cell(row=5, column=5).value, "人工复核")
            # 无敏感词命中时给出占位行
            ws3 = wb["敏感词命中"]
            self.assertEqual(ws3.cell(row=4, column=1).value, "（无敏感词命中）")


if __name__ == "__main__":
    unittest.main()
