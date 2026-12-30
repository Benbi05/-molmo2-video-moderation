"""报告生成：人类可读摘要 + JSON 落盘。"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

from ..detect.schemas import Report

ACTION_LABELS = {"pass": "通过", "review": "人工复核", "block": "拦截"}


def render_human(report: Report) -> str:
    lines: list[str] = []
    lines.append("=" * 60)
    lines.append(f"审核对象：{report.video}")
    lines.append(f"时长：{report.duration:.1f}s   窗口数：{report.window_count}")
    lines.append(f"处置结论：{ACTION_LABELS.get(report.action, report.action)}")
    lines.append("-" * 60)

    if report.categories:
        lines.append("命中类别：")
        for cv in report.categories:
            lines.append(f"  [{cv.name}] 严重度={cv.severity}  置信度={cv.confidence:.2f}")
            for ev in cv.evidence:
                lines.append(f"      @ {ev.t:.1f}s  {ev.desc}")
    else:
        lines.append("未检出有害内容。")

    if report.text_matches:
        lines.append("-" * 60)
        lines.append("敏感词命中：")
        for m in report.text_matches:
            lines.append(f"  [{m['category']}] {m['word']}（{m['severity']}）")

    if report.transcript:
        lines.append("-" * 60)
        lines.append(f"语音转写：{report.transcript[:200]}")
    if report.subtitle:
        lines.append(f"字幕文本：{report.subtitle[:200]}")

    lines.append("=" * 60)
    return "\n".join(lines)


def to_jsonable(report: Report) -> dict[str, Any]:
    d = report.to_dict()
    d["generated_at"] = datetime.now().isoformat(timespec="seconds")
    return d


def save_report(report: Report, out_path: str | Path) -> Path:
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(to_jsonable(report), f, ensure_ascii=False, indent=2)
    return out_path
