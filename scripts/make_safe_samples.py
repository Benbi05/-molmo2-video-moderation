"""生成安全样本视频（负样本）：用 ffmpeg 测试图样，明确无有害内容。

运行：python scripts/make_safe_samples.py
产物：dataset/safe/*.mp4，并在 dataset/labels.csv 追加 none/none 标签。
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import DATASET_DIR  # noqa: E402
from src.preprocess.ffmpeg_utils import run_ffmpeg  # noqa: E402

DURATION = 5  # 统一用输出参数 -t 控制时长（部分 lavfi 源如 mandelbrot 无 duration 选项）

SAMPLES = [
    ("safe_testsrc.mp4", "testsrc=size=640x480:rate=15"),
    ("safe_gradients.mp4", "gradients=size=640x480:rate=15"),
    ("safe_mandelbrot.mp4", "mandelbrot=size=640x480:rate=15"),
    ("safe_smptebars.mp4", "smptebars=size=640x480:rate=15"),
]


def main() -> None:
    safe_dir = DATASET_DIR / "safe"
    safe_dir.mkdir(parents=True, exist_ok=True)

    labels_path = DATASET_DIR / "labels.csv"
    for i, (name, src) in enumerate(SAMPLES, 1):
        out = safe_dir / name
        if out.exists():
            print(f"已存在，跳过：{out}")
            continue
        run_ffmpeg(["-f", "lavfi", "-i", src, "-t", str(DURATION), "-pix_fmt", "yuv420p", "-y", str(out)])
        print(f"生成：{out}")

        with open(labels_path, "a", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow([f"safe{i:03d}", f"safe/{name}", "none", "none", "generated"])

    print(f"标签已更新：{labels_path}")


if __name__ == "__main__":
    main()
