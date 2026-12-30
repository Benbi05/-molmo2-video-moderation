"""Molmo2 视觉模型客户端 + 无 GPU 时的 stub 兜底。

设计目标：让 run.py 在没有 GPU / 没有下载模型时也能跑通（走 stub），
在老师那台 4060 8GB 上则自动走真 Molmo2-4B（INT4 量化）。
所有重依赖（torch/transformers）都在方法内懒加载，import 本模块不触发安装检查。
"""
from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from typing import Any

log = logging.getLogger(__name__)


class BaseVisionModel(ABC):
    """视觉模型统一接口：输入 chat messages，输出文本。"""
    @abstractmethod
    def generate(self, messages: list[dict[str, Any]]) -> str:
        ...


class StubVisionModel(BaseVisionModel):
    """演示/无 GPU 占位模型：返回确定性的全 none 结论，保证流水线可端到端跑通。"""
    def generate(self, messages: list[dict[str, Any]]) -> str:
        cats = [
            {"id": "violence", "severity": "none", "confidence": 0.95, "evidence": []},
            {"id": "hate_speech", "severity": "none", "confidence": 0.95, "evidence": []},
            {"id": "sexual", "severity": "none", "confidence": 0.95, "evidence": []},
            {"id": "terrorism", "severity": "none", "confidence": 0.95, "evidence": []},
            {"id": "self_harm", "severity": "none", "confidence": 0.95, "evidence": []},
            {"id": "gambling_fraud", "severity": "none", "confidence": 0.95, "evidence": []},
            {"id": "vulgar", "severity": "none", "confidence": 0.95, "evidence": []},
        ]
        import json
        return json.dumps({"categories": cats}, ensure_ascii=False)


class Molmo2VisionModel(BaseVisionModel):
    """真 Molmo2 模型（transformers + bitsandbytes INT4）。"""
    def __init__(self, model_id: str, quantize: bool = True):
        self.model_id = model_id
        self.quantize = quantize
        self._model = None
        self._processor = None

    def load(self) -> None:
        import torch
        from transformers import (
            AutoModelForImageTextToText,
            AutoProcessor,
            BitsAndBytesConfig,
        )

        kwargs: dict[str, Any] = {"trust_remote_code": True, "device_map": "auto"}
        if self.quantize:
            kwargs["quantization_config"] = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_compute_dtype=torch.float16,
                bnb_4bit_use_double_quant=True,
            )
        log.info("加载 Molmo2：%s（%s）…", self.model_id, "int4" if self.quantize else "fp16")
        self._model = AutoModelForImageTextToText.from_pretrained(self.model_id, **kwargs)
        self._processor = AutoProcessor.from_pretrained(
            self.model_id, trust_remote_code=True, padding_side="left"
        )

    def generate(self, messages: list[dict[str, Any]]) -> str:
        import torch
        if self._model is None:
            self.load()

        inputs = self._processor.apply_chat_template(
            messages,
            tokenize=True,
            add_generation_prompt=True,
            return_tensors="pt",
            return_dict=True,
            padding=True,
        )
        device = next(self._model.parameters()).device
        inputs = {k: v.to(device) for k, v in inputs.items()}

        with torch.inference_mode():
            generated = self._model.generate(**inputs, max_new_tokens=512, do_sample=False)

        input_len = inputs["input_ids"].shape[1]
        return self._processor.decode(generated[0][input_len:], skip_special_tokens=True)


def build_vision_model(model_config: dict[str, Any], force_mock: bool = False) -> BaseVisionModel:
    """按环境自动选真模型还是 stub。"""
    if force_mock:
        log.warning("已指定 --mock：使用占位视觉模型（演示模式）")
        return StubVisionModel()

    try:
        import torch
        cuda_ok = torch.cuda.is_available()
    except Exception:
        cuda_ok = False

    if not cuda_ok:
        log.warning("未检测到可用 CUDA/GPU，使用占位视觉模型（演示模式，无真实判定）")
        return StubVisionModel()

    model_id = model_config.get("id", "allenai/Molmo2-4B")
    quantize = model_config.get("quantization", "int4") != "none"
    try:
        m = Molmo2VisionModel(model_id, quantize=quantize)
        m.load()
        return m
    except Exception as e:  # 下载失败/显存不足等，兜底不崩
        log.warning("加载 Molmo2 失败（%s），回退占位视觉模型（演示模式）", e)
        return StubVisionModel()
