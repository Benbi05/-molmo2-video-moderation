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
    缩放按「长边不超过 width」等比缩小：竖屏视频不会被放大成 640x1130，
    避免 Molmo2 图像处理器切成过多 crop 导致 8GB 显存 OOM。
    """
    video_path = Path(video_path)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    duration = get_duration(video_path)
    if duration <= 0:
        duration = 1.0
    fps = max(num_frames / duration, 0.01)
    scale = (
        f"scale='if(gte(iw,ih),min({width},iw),-2)':"
        f"'if(gte(iw,ih),-2,min({width},ih))'"
    )

    run_ffmpeg([
        "-i", str(video_path),
        "-vf", f"fps={fps:.6f},{scale}",
        "-q:v", "2",
        str(out_dir / "frame_%03d.jpg"),
    ])

    frames = sorted(out_dir.glob("frame_*.jpg"))[:num_frames]
    return frames
