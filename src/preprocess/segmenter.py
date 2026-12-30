"""长视频分块：把总时长切成若干时间窗口。"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Window:
    start: float
    end: float


def segment(duration: float, window_seconds: float) -> list[Window]:
    """把 [0, duration] 切成 window_seconds 的窗口。"""
    if duration <= 0 or window_seconds <= 0:
        return [Window(0.0, max(duration, 0.0))]
    windows = []
    start = 0.0
    while start < duration:
        end = min(start + window_seconds, duration)
        windows.append(Window(start, end))
        start = end
    return windows
