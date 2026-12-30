#!/usr/bin/env python3
"""基于 Molmo2 的视频内容审核系统 —— 统一入口。

老师运行方式：
    python run.py                     # 无参：跑内置演示（优先 dataset 里第一条视频，否则文本演示）
    python run.py --video <路径>       # 审核单个视频
    python run.py --dir <目录>         # 批量审核目录下所有视频
    python run.py --text "<句子>"      # 审核单条文本（测仇恨言论/色情文本分支）
    python run.py --mock              # 强制占位模型（无 GPU / 无模型时演示流程）

首次运行若检测到 CUDA 会自动下载 Molmo2-4B（INT4）并缓存；无 GPU 或下载失败会自动回退占位模型，
保证流程永远能跑通、不崩。
"""
from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

# Windows 控制台强制 UTF-8，避免中文输出乱码
try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

# 让 `python run.py` 不依赖安装即可 import src
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.config import (  # noqa: E402
    DATASET_DIR,
    get_model_config,
    get_pipeline_config,
    get_taxonomy,
)
from src.ingest.loader import list_videos  # noqa: E402
from src.logging_setup import setup_logging  # noqa: E402
from src.pipeline import ModerationPipeline  # noqa: E402
from src.report.report import render_human, save_report  # noqa: E402

log = logging.getLogger("run")

# 内置文本演示（无视频时兜底，保证 python run.py 一定有可见输出）
DEMO_TEXT = "你们这些外地人都是废物，赶紧滚出去。"


def _find_demo_video() -> Path | None:
    """在 dataset 里找第一条可用视频作为演示样本。"""
    for sub in ("safe", "violence", "sexual"):
        videos = list_videos(DATASET_DIR / sub)
        if videos:
            return videos[0]
    return None


def build_pipeline(force_mock: bool = False) -> ModerationPipeline:
    return ModerationPipeline(
        model_config=get_model_config(),
        taxonomy=get_taxonomy(),
        pipeline_config=get_pipeline_config(),
        force_mock=force_mock,
    )


def _handle_video(pipeline: ModerationPipeline, video: Path, out_dir: Path) -> None:
    log.info("开始审核视频：%s", video)
    report = pipeline.process_video(video)
    print(render_human(report))
    out = save_report(report, out_dir / (video.stem + ".json"))
    log.info("报告已保存：%s", out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="基于 Molmo2 的视频内容审核系统")
    parser.add_argument("--video", help="审核单个视频文件")
    parser.add_argument("--dir", help="批量审核目录下所有视频")
    parser.add_argument("--text", help="审核单条文本")
    parser.add_argument("--mock", action="store_true", help="强制使用占位模型（无需 GPU/模型）")
    parser.add_argument("--output", default="output", help="报告输出目录（默认 output/）")
    parser.add_argument("-v", "--verbose", action="store_true", help="详细日志")
    args = parser.parse_args(argv)

    setup_logging(args.verbose)
    out_dir = Path(args.output)

    pipeline = build_pipeline(force_mock=args.mock)

    if args.text:
        report = pipeline.process_text(args.text)
        print(render_human(report))
        save_report(report, out_dir / "text.json")
        return 0

    if args.video:
        _handle_video(pipeline, Path(args.video), out_dir)
        return 0

    if args.dir:
        videos = list_videos(args.dir)
        if not videos:
            log.error("目录下未找到视频：%s", args.dir)
            return 1
        log.info("共发现 %d 个视频", len(videos))
        for v in videos:
            _handle_video(pipeline, v, out_dir)
        return 0

    # 无参：跑内置演示
    demo = _find_demo_video()
    if demo is not None:
        log.info("未指定输入，使用 dataset 演示视频：%s", demo)
        _handle_video(pipeline, demo, out_dir)
    else:
        log.info("未指定输入且无演示视频，使用内置文本演示：%s", DEMO_TEXT)
        report = pipeline.process_text(DEMO_TEXT)
        print(render_human(report))
        save_report(report, out_dir / "demo_text.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
