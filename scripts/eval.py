"""文本分支评测：关键词匹配 vs 标注真值，输出各类别 precision/recall/F1。

运行：python scripts/eval.py   （纯文本、CPU、无需 GPU/模型）
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import DATASET_DIR, get_taxonomy  # noqa: E402
from src.detect.text import SensitiveWordFilter, TextModerationDetector  # noqa: E402


def main() -> None:
    categories = get_taxonomy()["categories"]
    detector = TextModerationDetector(
        SensitiveWordFilter(DATASET_DIR / "words" / "sensitive_words.csv"),
        categories,
    )

    samples_path = DATASET_DIR / "text" / "samples.csv"
    with open(samples_path, "r", encoding="utf-8") as f:
        samples = list(csv.DictReader(f))

    stats = {c["id"]: {"tp": 0, "fp": 0, "fn": 0} for c in categories}
    for row in samples:
        gt_cat = row["category"]
        verdicts, _ = detector.detect(row["text"], source="text")
        pred_cats = {v.category for v in verdicts if v.severity != "none"}
        for cid in stats:
            gt_pos = gt_cat == cid
            pred_pos = cid in pred_cats
            if gt_pos and pred_pos:
                stats[cid]["tp"] += 1
            elif pred_pos and not gt_pos:
                stats[cid]["fp"] += 1
            elif gt_pos and not pred_pos:
                stats[cid]["fn"] += 1

    print("=" * 44)
    print("文本分支评测（关键词匹配 vs 标注真值）")
    print(f"{'类别':<18}{'Prec':>8}{'Rec':>8}{'F1':>8}")
    print("-" * 44)
    for c in categories:
        cid = c["id"]
        tp, fp, fn = stats[cid]["tp"], stats[cid]["fp"], stats[cid]["fn"]
        p = tp / (tp + fp) if tp + fp else 0.0
        r = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * p * r / (p + r) if p + r else 0.0
        print(f"{cid:<18}{p:>8.2f}{r:>8.2f}{f1:>8.2f}")
    print("=" * 44)


if __name__ == "__main__":
    main()
