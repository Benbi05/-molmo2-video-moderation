"""审核结论的数据结构 + 严重度工具。

用 dataclass（零额外依赖），全项目统一这几个结构，避免各模块各写一套。
"""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any


@dataclass
class Evidence:
    """一条取证：时间戳（秒）+ 描述。"""
    t: float
    desc: str = ""


@dataclass
class CategoryVerdict:
    """单个类别的判定。"""
    category: str            # 类别 id，如 violence
    name: str                # 中文名，如 暴力
    severity: str            # none/low/medium/high/hit
    confidence: float        # 0~1
    evidence: list[Evidence] = field(default_factory=list)


@dataclass
class WindowVerdict:
    """一个时间窗口的视觉判定。"""
    start: float
    end: float
    categories: list[CategoryVerdict] = field(default_factory=list)


@dataclass
class Report:
    """视频级审核报告（最终产物）。"""
    video: str
    duration: float = 0.0
    action: str = "pass"                       # pass/review/block
    categories: list[CategoryVerdict] = field(default_factory=list)
    transcript: str = ""                       # ASR 转写全文
    subtitle: str = ""                         # 字幕文本
    window_count: int = 0
    text_matches: list[dict] = field(default_factory=list)  # 命中的敏感词

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        return d


# ---------------------------------------------------------------------------
# 严重度工具
# ---------------------------------------------------------------------------

def severity_rank(severity: str) -> int:
    """严重度 -> 数值，用于取最大/比较。binary 类的 hit 与 graded 的 low 同档。"""
    return {"none": 0, "low": 1, "medium": 2, "high": 3, "hit": 1}.get(severity, 0)


def max_severity(a: str, b: str) -> str:
    """返回两个严重度里更严重的一个。"""
    return a if severity_rank(a) >= severity_rank(b) else b


def clamp_severity(severity: str, levels: list[str]) -> str:
    """把模型给的严重度规整到合法档位；非法则回 none。"""
    if severity in levels:
        return severity
    return "none"


def clamp_confidence(x: float) -> float:
    try:
        return max(0.0, min(1.0, float(x)))
    except (TypeError, ValueError):
        return 0.0


def default_verdicts(category_ids: list[str], names: dict[str, str]) -> list[CategoryVerdict]:
    """构造一份全 none 的判定（模型解析失败 / stub 兜底时用）。"""
    return [
        CategoryVerdict(category=cid, name=names.get(cid, cid), severity="none", confidence=0.0)
        for cid in category_ids
    ]
