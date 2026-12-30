"""策略引擎：把命中类别映射成处置动作（pass/review/block）。"""
from __future__ import annotations

from typing import Any

from ..detect.schemas import CategoryVerdict, severity_rank


def decide(
    flagged: list[CategoryVerdict],
    policy_config: dict[str, Any],
) -> str:
    """按规则给每条命中找动作，取优先级最高（最严重）的。"""
    priority = policy_config.get("action_priority", ["block", "review", "pass"])
    rank = {a: i for i, a in enumerate(priority)}
    rules = policy_config.get("rules", [])

    action = "pass"
    for cv in flagged:
        for r in rules:
            if r.get("category") != cv.category:
                continue
            min_sev = r.get("min_severity", "none")
            if severity_rank(cv.severity) >= severity_rank(min_sev):
                cand = r.get("action", "pass")
                if rank.get(cand, len(priority)) < rank.get(action, len(priority)):
                    action = cand
    return action
