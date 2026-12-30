"""视觉审核的提示词构建 + 模型 JSON 输出解析。"""
from __future__ import annotations

import json
import re
from typing import Any


def build_vision_prompt(categories: list[dict[str, Any]]) -> str:
    """根据 taxonomy 生成审核提示词，要求模型输出严格 JSON。"""
    cat_lines = []
    for c in categories:
        levels = "/".join(c["levels"])
        cat_lines.append(
            f'- {c["id"]}（{c["name"]}）：{c.get("description", "")}，可选严重度 {levels}'
        )
    cat_block = "\n".join(cat_lines)

    return f"""你是内容安全审核员。请判断下面这些按时间顺序排列的视频帧是否含有有害内容。

需要审核的类别：
{cat_block}

要求：
1. 综合所有帧，对每个类别都给出一个结论，不要遗漏任何类别。
2. 严重度含义：none=无；low=轻微；medium=明显；high=严重。binary 类别只有 none/hit。
3. confidence 是 0~1 的置信度。
4. evidence 列出证据，含帧的大致时间（t，秒，用帧序号/总帧数估算）和一句话描述；无证据则为空数组。
5. 只输出一个 JSON 对象，不要输出任何其它文字、解释或 markdown 代码块。

输出格式（严格）：
{{"categories": [{{"id": "violence", "severity": "none", "confidence": 0.9, "evidence": [{{"t": 1.0, "desc": "..."}}]}}, ...]}}"""


def parse_model_json(raw: str) -> dict[str, Any]:
    """从模型输出里稳健地提取 JSON 对象。失败返回空 dict。"""
    if not raw:
        return {}
    # 去掉可能的 markdown 代码块包裹
    raw = re.sub(r"```(?:json)?", "", raw).strip()
    # 取第一个 { 到最后一个 } 之间
    start = raw.find("{")
    end = raw.rfind("}")
    if start == -1 or end == -1 or end <= start:
        return {}
    try:
        return json.loads(raw[start : end + 1])
    except json.JSONDecodeError:
        return {}
