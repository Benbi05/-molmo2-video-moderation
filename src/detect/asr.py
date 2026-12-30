"""语音分支：faster-whisper 中文转写（CPU 运行），带 stub 兜底。"""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

log = logging.getLogger(__name__)


class BaseTranscriber:
    def transcribe(self, audio_path: str | Path) -> str:
        raise NotImplementedError


class StubTranscriber(BaseTranscriber):
    def transcribe(self, audio_path: str | Path) -> str:
        return ""


class FasterWhisperTranscriber(BaseTranscriber):
    def __init__(self, model_size: str = "small", language: str = "zh"):
        self.model_size = model_size
        self.language = language
        self._model = None

    def _load(self) -> None:
        from faster_whisper import WhisperModel
        log.info("加载 ASR 模型 faster-whisper（%s，CPU）…", self.model_size)
        self._model = WhisperModel(self.model_size, device="cpu", compute_type="int8")

    def transcribe(self, audio_path: str | Path) -> str:
        if self._model is None:
            self._load()
        segments, _info = self._model.transcribe(
            str(audio_path), language=self.language, beam_size=5
        )
        return "".join(seg.text for seg in segments)


def build_transcriber(asr_config: dict[str, Any], force_mock: bool = False) -> BaseTranscriber:
    if force_mock:
        return StubTranscriber()
    model_size = asr_config.get("model_size", "small")
    language = asr_config.get("language", "zh")
    try:
        return FasterWhisperTranscriber(model_size=model_size, language=language)
    except Exception as e:
        log.warning("加载 ASR 失败（%s），跳过语音转写", e)
        return StubTranscriber()
