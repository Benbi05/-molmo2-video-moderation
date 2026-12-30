"""ffmpeg/ffprobe 定位与子进程封装。

优先用系统 ffmpeg，找不到则退回 imageio-ffmpeg 自带的静态二进制，
保证 `pip install -r requirements.txt` 后抽帧即可用，无需另装 ffmpeg。
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

_ffmpeg_exe: str | None = None
_ffprobe_exe: str | None = None


def get_ffmpeg_exe() -> str:
    global _ffmpeg_exe
    if _ffmpeg_exe is None:
        exe = shutil.which("ffmpeg")
        if not exe:
            try:
                import imageio_ffmpeg
                exe = imageio_ffmpeg.get_ffmpeg_exe()
            except Exception:
                exe = None
        if not exe:
            raise RuntimeError(
                "未找到 ffmpeg。请安装 ffmpeg 并加入 PATH，或 `pip install imageio-ffmpeg`。"
            )
        _ffmpeg_exe = exe
    return _ffmpeg_exe


def get_ffprobe_exe() -> str:
    global _ffprobe_exe
    if _ffprobe_exe is None:
        exe = shutil.which("ffprobe")
        if not exe:
            # imageio-ffmpeg 只带 ffmpeg，不带 ffprobe；用 ffmpeg -i 解析兜底
            _ffprobe_exe = ""
            return _ffprobe_exe
        _ffprobe_exe = exe
    return _ffprobe_exe


def run_ffmpeg(args: list[str], check: bool = True) -> subprocess.CompletedProcess:
    cmd = [get_ffmpeg_exe(), "-hide_banner", "-loglevel", "error", *args]
    # 显式 utf-8：Windows 默认 gbk 解码含中文路径的 ffmpeg 输出会失败
    return subprocess.run(
        cmd, check=check, capture_output=True, text=True,
        encoding="utf-8", errors="replace",
    )


def get_duration(video_path: str | Path) -> float:
    """用 ffprobe 拿时长；拿不到则用 ffmpeg 兜底，再失败返回 0。"""
    video_path = str(video_path)
    ffprobe = get_ffprobe_exe()
    if ffprobe:
        try:
            out = subprocess.run(
                [
                    ffprobe, "-v", "error",
                    "-show_entries", "format=duration",
                    "-of", "default=noprint_wrappers=1:nokey=1",
                    video_path,
                ],
                check=True, capture_output=True, text=True,
                encoding="utf-8", errors="replace",
            ).stdout.strip()
            return float(out)
        except Exception:
            pass
    # 兜底：ffmpeg -i 的 stderr 里带 Duration
    try:
        p = subprocess.run(
            [get_ffmpeg_exe(), "-hide_banner", "-i", video_path],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        for line in p.stderr.splitlines():
            if "Duration:" in line:
                dur = line.split("Duration:")[1].split(",")[0].strip()  # HH:MM:SS.xx
                h, m, s = dur.split(":")
                return int(h) * 3600 + int(m) * 60 + float(s)
    except Exception:
        pass
    return 0.0
