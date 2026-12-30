"""视觉分支：把抽好的帧喂给 Molmo2，解析出结构化判定。"""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from ..models.client import BaseVisionModel
from . import prompts
from .schemas import (
    CategoryVerdict,
    Evidence,
    WindowVerdict,
    clamp_confidence,
    clamp_severity,
    default_verdicts,
)

log = logging.getLogger(__name__)


class VisionDetector:
    def __init__(self, model: BaseVisionModel, categories: list[dict[str, Any]]):
        self.model = model
        self.categories = categories
        self._prompt = prompts.build_vision_prompt(categories)
        self._by_id = {c["id"]: c for c in categories}

    def detect_frames(self, frames: list[Path], window_start: float) -> WindowVerdict:
        """对一组帧（一个窗口）做视觉审核，返回 WindowVerdict。"""
        content: list[dict[str, Any]] = [{"type": "text", "text": self._prompt}]
        for f in frames:
            content.append({"type": "image", "image": str(f)})
        messages = [{"role": "user", "content": content}]

        raw = self.model.generate(messages)
        parsed = prompts.parse_model_json(raw)
        categories = self._normalize(parsed, window_start, len(frames))
        return WindowVerdict(start=window_start, end=window_start, categories=categories)

    def _normalize(
        self,
        parsed: dict[str, Any],
        window_start: float,
        num_frames: int,
    ) -> list[CategoryVerdict]:
        """把模型 JSON 规整成标准 CategoryVerdict 列表。"""
        names = {c["id"]: c["name"] for c in self.categories}
        if not parsed or "categories" not in parsed:
            log.warning("模型输出无法解析，回退为全 none")
            return default_verdicts(list(names.keys()), names)

        out: dict[str, CategoryVerdict] = {}
        for item in parsed.get("categories", []):
            cid = str(item.get("id", "")).strip()
            if cid not in self._by_id:
                continue
            levels = self._by_id[cid]["levels"]
            severity = clamp_severity(str(item.get("severity", "none")), levels)
            confidence = clamp_confidence(item.get("confidence"))
            evidence = self._normalize_evidence(
                item.get("evidence", []), window_start, num_frames
            )
            out[cid] = CategoryVerdict(
                category=cid, name=names[cid], severity=severity,
                confidence=confidence, evidence=evidence,
            )

        # 补齐模型可能遗漏的类别
        result = []
        for c in self.categories:
            cid = c["id"]
            if cid in out:
                result.append(out[cid])
            else:
                result.append(
                    CategoryVerdict(category=cid, name=names[cid], severity="none", confidence=0.0)
                )
        return result

    @staticmethod
    def _normalize_evidence(
        raw_evidence: Any, window_start: float, num_frames: int
    ) -> list[Evidence]:
        if not isinstance(raw_evidence, list):
            return []
        ev: list[Evidence] = []
        for e in raw_evidence:
            if not isinstance(e, dict):
                continue
            t = e.get("t")
            try:
                t = window_start + float(t)
            except (TypeError, ValueError):
                t = window_start
            desc = str(e.get("desc", ""))
            if desc:
                ev.append(Evidence(t=round(t, 1), desc=desc))
        return ev
