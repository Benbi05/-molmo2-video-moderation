"""融合：把视觉窗口判定 + 文本判定合并成视频级结论。"""
from __future__ import annotations

from typing import Any

from ..detect.schemas import CategoryVerdict, Evidence, WindowVerdict, severity_rank


def _dedupe_evidence(evidence: list[Evidence]) -> list[Evidence]:
    seen: set[tuple[float, str]] = set()
    out: list[Evidence] = []
    for ev in evidence:
        key = (ev.t, ev.desc)
        if key not in seen:
            seen.add(key)
            out.append(ev)
    return out


def fuse(
    visual_windows: list[WindowVerdict],
    text_verdicts: list[CategoryVerdict],
    categories: list[dict[str, Any]],
    min_confidence: float,
    top_k: int,
) -> list[CategoryVerdict]:
    """合并视觉与文本判定，按类别取最大严重度/置信度，聚合证据，只保留命中的类别。"""
    names = {c["id"]: c["name"] for c in categories}
    agg: dict[str, dict[str, Any]] = {}

    def add(cv: CategoryVerdict) -> None:
        if cv.severity == "none" or cv.confidence < min_confidence:
            return
        e = agg.setdefault(cv.category, {"severity": "none", "confidence": 0.0, "evidence": []})
        if severity_rank(cv.severity) > severity_rank(e["severity"]):
            e["severity"] = cv.severity
        e["confidence"] = max(e["confidence"], cv.confidence)
        e["evidence"].extend(cv.evidence)

    for w in visual_windows:
        for cv in w.categories:
            add(cv)
    for cv in text_verdicts:
        add(cv)

    result = []
    for cid, e in agg.items():
        result.append(
            CategoryVerdict(
                category=cid,
                name=names.get(cid, cid),
                severity=e["severity"],
                confidence=round(float(e["confidence"]), 3),
                evidence=_dedupe_evidence(e["evidence"])[:top_k],
            )
        )
    result.sort(key=lambda r: (-severity_rank(r.severity), -r.confidence))
    return result
