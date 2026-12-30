"""抽音频：转成 16kHz 单声道 wav，供 ASR 使用。"""
from __future__ import annotations

from pathlib import Path

from .ffmpeg_utils import run_ffmpeg


def extract_audio(
    video_path: str | Path,
    out_path: str | Path,
    sample_rate: int = 16000,
    channels: int = 1,
) -> Path:
    """抽取音频轨为 wav。若无音频轨会抛错，由调用方捕获后跳过。"""
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    run_ffmpeg([
        "-i", str(video_path),
        "-vn",                      # 丢弃视频
        "-ac", str(channels),
        "-ar", str(sample_rate),
        "-y",
        str(out_path),
    ])
    return out_path


def has_audio(video_path: str | Path) -> bool:
    """粗略判断是否有音频轨（-i 的 stderr 里出现 Audio）。"""
    import subprocess
    from .ffmpeg_utils import get_ffmpeg_exe
    p = subprocess.run(
        [get_ffmpeg_exe(), "-hide_banner", "-i", str(video_path)],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    return "Audio:" in p.stderr
