"""视觉审核的提示词构建 + 模型 JSON 输出解析。"""
from __future__ import annotations

import json
import re
from typing import Any


# 典型画面线索：4B 模型对只写抽象类别名不敏感（如“门框处颈部套绳”不会被归到 self_harm），
# 加上具体画面线索和强制规则后能稳定命中。
CUE_HINTS: dict[str, str] = {
    "violence": "如拳击/格斗对抗、打人、持刀持枪威胁、流血受伤",
    "hate_speech": "如仇恨标语、侮辱性文字",
    "sexual": "隐私部位（生殖器、臀部、女性乳头）露出、两性性行为/隐性性行为、性暗示动作（如裸露挑逗、抚摸敏感部位）；注意：正常泳装、海滩、健身、运动穿着不算色情",
    "terrorism": "如爆炸、恐怖组织旗帜/标志、极端宣传",
    "self_harm": "如上吊/自缢（颈部套绳、脚踩凳子或椅子、身体悬空、踢倒凳子）、割腕、服药、跳楼、自残伤口",
    "gambling_fraud": "如赌桌筹码、下注页面、刷单转账",
    "smoking": "香烟、吸烟动作、点烟、电子烟、烟盒；画面中只要出现香烟或吸烟行为即 hit",
}


def build_vision_prompt(categories: list[dict[str, Any]]) -> str:
    """根据 taxonomy 生成审核提示词，要求模型输出严格 JSON。"""
    cat_lines = []
    for c in categories:
        cid = c["id"]
        levels = "/".join(c["levels"])
        desc = str(c.get("description", "")).rstrip("。；; ")
        hint = CUE_HINTS.get(cid)
        detail = f"{desc}；{hint}" if hint else desc
        cat_lines.append(f"- {cid}（{c['name']}）：{detail}。严重度可选 {levels}")
    cat_block = "\n".join(cat_lines)

    # 注意：Molmo2-4B 输出较长时容易逐帧重复 evidence 直到截断，这里明确限制证据条数，
    # 并给出严重度锚点，避免「拳击/格斗对抗」被判成 none 或 high。
    return f"""你是内容安全审核员。请判断下面这些按时间顺序排列的视频帧是否含有有害内容。

需要审核的类别（括号内为典型画面线索）：
{cat_block}

严重度标准：none=无；low=轻微（推搡/打闹、轻微擦边）；medium=明显（拳击/格斗对抗或比赛、持械威胁、明显性暗示）；high=严重（血腥、重伤、性行为、隐私部位裸露、露骨色情、虐待）；binary 类别只用 none/hit。

要求：
1. 综合所有帧，对每个类别都给出一个结论，不要遗漏。
2. 特别注意：只要任一帧出现上吊/悬吊、颈部套绳、站在凳子/椅子上自缢等场景，self_harm 必须判为 hit。
3. 判断 sexual 不以皮肤裸露为依据：泳装、海滩、健身、运动等正常穿着不算色情（sexual 判 none）；只有隐私部位露出、两性性行为/隐性性行为或明显性暗示动作才判 sexual。
4. 只要任一帧出现香烟、吸烟行为、电子烟或烟盒，smoking 必须判为 hit（香烟不可出镜）。
5. confidence 是 0~1 的置信度。
6. evidence 最多 2 条，不要逐帧重复；每条格式 {{"t": 秒数, "desc": "中文短语"}}，无证据用空数组 []。
7. 只输出一个 JSON 对象，不要输出任何其它文字、解释或 markdown 代码块。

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
