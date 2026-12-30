"""文本分支：敏感词匹配 + 规则打分（仇恨言论 / 色情 / 违法等文本类别的落点）。

纯 Python 实现，零额外依赖、CPU 运行，避免在 GPU 上烧小模型的显存。
"""
from __future__ import annotations

import csv
import logging
from pathlib import Path
from typing import Any

from .schemas import CategoryVerdict, Evidence, max_severity

log = logging.getLogger(__name__)


class SensitiveWordFilter:
    """从 CSV（category,word,severity）加载敏感词，做大小写无关的子串匹配。"""

    def __init__(self, words_csv: str | Path):
        self.words: list[tuple[str, str, str]] = []  # (category, word, severity)
        path = Path(words_csv)
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    cat = (row.get("category") or "").strip()
                    word = (row.get("word") or "").strip()
                    sev = (row.get("severity") or "low").strip()
                    if cat and word:
                        self.words.append((cat, word, sev))
        else:
            log.warning("敏感词表不存在：%s（文本分支将不命中）", path)

    def scan(self, text: str) -> list[dict[str, str]]:
        """返回命中的 [{category, word, severity}, ...]，按最长匹配去重。"""
        if not text:
            return []
        lowered = text.lower()
        hits: list[dict[str, str]] = []
        seen: set[str] = set()
        # 先按词长降序，让长词优先（避免短词子串误命中）
        for cat, word, sev in sorted(self.words, key=lambda w: -len(w[1])):
            if word in lowered and word not in seen:
                seen.add(word)
                hits.append({"category": cat, "word": word, "severity": sev})
        return hits


class TextModerationDetector:
    """把敏感词命中转成 CategoryVerdict（按类别取最大严重度）。"""

    def __init__(self, word_filter: SensitiveWordFilter, categories: list[dict[str, Any]]):
        self.word_filter = word_filter
        self._by_id = {c["id"]: c for c in categories}
        self._names = {c["id"]: c["name"] for c in categories}

    def detect(self, text: str, source: str = "text") -> tuple[list[CategoryVerdict], list[dict]]:
        """返回 (类别判定列表, 命中明细)。source 用于证据描述。"""
        hits = self.word_filter.scan(text)
        by_cat: dict[str, list[dict]] = {}
        for h in hits:
            by_cat.setdefault(h["category"], []).append(h)

        verdicts: list[CategoryVerdict] = []
        for c in self._by_id.values():
            cid = c["id"]
            chits = by_cat.get(cid, [])
            if not chits:
                continue  # 没命中的类别不输出（视觉分支已给全 none 兜底）
            severity = "none"
            for h in chits:
                severity = max_severity(severity, h["severity"])
            confidence = min(0.95, 0.5 + 0.15 * len(chits))
            evidence = [
                Evidence(t=0.0, desc=f'{source}命中敏感词："{h["word"]}"')
                for h in chits[:3]
            ]
            verdicts.append(
                CategoryVerdict(
                    category=cid, name=self._names[cid],
                    severity=severity, confidence=confidence, evidence=evidence,
                )
            )
        return verdicts, hits
