"""抽帧：按时间均匀抽 N 帧，缩放后存 jpg。"""
from __future__ import annotations

from pathlib import Path

from .ffmpeg_utils import get_duration, run_ffmpeg


def sample_frames(
    video_path: str | Path,
    out_dir: str | Path,
    num_frames: int = 8,
    width: int = 640,
) -> list[Path]:
    """从视频均匀抽 num_frames 帧到 out_dir，返回帧文件路径列表（按时间排序）。

    用 fps = num_frames / duration 让 ffmpeg 均匀取样，再截取前 num_frames 张。
    """
    video_path = Path(video_path)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    duration = get_duration(video_path)
    if duration <= 0:
        duration = 1.0
    fps = max(num_frames / duration, 0.01)

    run_ffmpeg([
        "-i", str(video_path),
        "-vf", f"fps={fps:.6f},scale={width}:-2",
        "-q:v", "2",
        str(out_dir / "frame_%03d.jpg"),
    ])

    frames = sorted(out_dir.glob("frame_*.jpg"))[:num_frames]
    return frames
