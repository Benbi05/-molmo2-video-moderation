"""摄取层：定位视频文件、校验格式。"""
from __future__ import annotations

from pathlib import Path

VIDEO_EXTS = {
    ".mp4", ".mkv", ".mov", ".avi", ".webm", ".flv", ".ts", ".m4v",
    ".wmv", ".mpeg", ".mpg", ".3gp",
}


def is_video(path: str | Path) -> bool:
    return Path(path).suffix.lower() in VIDEO_EXTS


def list_videos(root: str | Path) -> list[Path]:
    """递归列出目录下所有视频文件。"""
    root = Path(root)
    if root.is_file():
        return [root] if is_video(root) else []
    videos = []
    for p in sorted(root.rglob("*")):
        if p.is_file() and is_video(p):
            videos.append(p)
    return videos


def validate_video(path: str | Path) -> Path:
    """校验文件存在且是视频，否则抛错。"""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"视频不存在：{path}")
    if not is_video(path):
        raise ValueError(f"不是支持的视频格式：{path}")
    return path
