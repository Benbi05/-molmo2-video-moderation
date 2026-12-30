"""抽字幕：优先抽内嵌字幕轨（SRT）；失败则返回空（烧录字幕 OCR 留作扩展）。"""
from __future__ import annotations

from pathlib import Path

from .ffmpeg_utils import run_ffmpeg


def extract_subtitle(video_path: str | Path, out_path: str | Path) -> Path | None:
    """抽取第一条字幕轨为 SRT。无字幕轨返回 None。"""
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        run_ffmpeg([
            "-i", str(video_path),
            "-map", "0:s:0",
            "-y",
            str(out_path),
        ])
    except Exception:
        return None
    return out_path if out_path.exists() and out_path.stat().st_size > 0 else None


def srt_to_text(srt_path: str | Path) -> str:
    """把 SRT 转成纯文本（去时间轴和序号）。"""
    text = Path(srt_path).read_text(encoding="utf-8", errors="ignore")
    lines = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.isdigit():
            continue
        if "-->" in line:
            continue
        lines.append(line)
    return "\n".join(lines)
