"""审核流水线编排：把摄取/预处理/检测/融合/策略串起来。"""
from __future__ import annotations

import logging
import math
import tempfile
from pathlib import Path
from typing import Any

from .config import DATASET_DIR
from .detect.asr import build_transcriber
from .detect.schemas import Report, WindowVerdict
from .detect.text import SensitiveWordFilter, TextModerationDetector
from .detect.vision import VisionDetector
from .fuse.fusion import fuse
from .ingest.loader import validate_video
from .models.client import build_vision_model
from .policy.policy import decide
from .preprocess.audio_extract import extract_audio, has_audio
from .preprocess.frame_sampler import sample_frames
from .preprocess.segmenter import segment
from .preprocess.subtitle_extract import extract_subtitle, srt_to_text

log = logging.getLogger(__name__)

MAX_WINDOWS = 12  # 控制单视频最长推理时间，避免笔记本跑太久


class ModerationPipeline:
    def __init__(
        self,
        model_config: dict[str, Any],
        taxonomy: dict[str, Any],
        pipeline_config: dict[str, Any],
        force_mock: bool = False,
    ):
        self.categories = taxonomy["categories"]
        self.policy_config = taxonomy.get("policy", {})
        self.preprocess_cfg = pipeline_config.get("preprocess", {})
        self.fusion_cfg = pipeline_config.get("fusion", {})
        self.report_cfg = pipeline_config.get("report", {})

        # 视觉模型懒加载：--text 文本分支不触发 Molmo2 加载（省 40s 加载 + 显存）
        self._model_config = model_config
        self._force_mock = force_mock
        self._vision: VisionDetector | None = None
        self.transcriber = build_transcriber(model_config.get("asr", {}), force_mock=force_mock)
        self.word_filter = SensitiveWordFilter(DATASET_DIR / "words" / "sensitive_words.csv")
        self.text_detector = TextModerationDetector(self.word_filter, self.categories)

    @property
    def vision(self) -> VisionDetector:
        if self._vision is None:
            self._vision = VisionDetector(
                build_vision_model(self._model_config, force_mock=self._force_mock),
                self.categories,
            )
        return self._vision

    # ------------------------------------------------------------------
    # 视频
    # ------------------------------------------------------------------
    def process_video(self, video_path: str | Path) -> Report:
        video_path = validate_video(video_path)
        from .preprocess.ffmpeg_utils import get_duration

        duration = get_duration(video_path)
        window_seconds = float(self.preprocess_cfg.get("window_seconds", 60))
        frames_per_window = int(self.preprocess_cfg.get("frames_per_window", 8))
        width = int(self.preprocess_cfg.get("frame_width", 640))
        min_conf = float(self.fusion_cfg.get("min_confidence", 0.3))
        top_k = int(self.report_cfg.get("top_k_evidence", 3))

        windows = segment(duration, window_seconds)[:MAX_WINDOWS]
        n_windows = len(windows)

        work_dir = Path(tempfile.mkdtemp(prefix="molmo_mod_"))
        try:
            # 1) 全片均匀抽帧，再按窗口切分
            total_frames = n_windows * frames_per_window
            frames = sample_frames(video_path, work_dir / "frames", num_frames=total_frames, width=width)
            visual_windows: list[WindowVerdict] = []
            if frames:
                per_window = max(1, math.ceil(len(frames) / n_windows))
                for i, w in enumerate(windows):
                    chunk = frames[i * per_window : (i + 1) * per_window]
                    if not chunk:
                        break
                    visual_windows.append(self.vision.detect_frames(chunk, w.start))
            else:
                log.warning("抽帧为空，视觉分支跳过")

            # 2) 音频 -> 转写
            transcript = ""
            if has_audio(video_path):
                try:
                    audio = extract_audio(video_path, work_dir / "audio.wav",
                                          sample_rate=int(self.preprocess_cfg.get("audio_sample_rate", 16000)),
                                          channels=int(self.preprocess_cfg.get("audio_channels", 1)))
                    transcript = self.transcriber.transcribe(audio)
                except Exception as e:
                    log.warning("音频/转写失败：%s", e)

            # 3) 字幕
            subtitle = ""
            srt = extract_subtitle(video_path, work_dir / "subtitle.srt")
            if srt:
                subtitle = srt_to_text(srt)

            # 4) 文本分支（转写 + 字幕）
            text_verdicts, text_matches = self.text_detector.detect(
                f"{transcript}\n{subtitle}", source="语音/字幕"
            )

            # 5) 融合 + 策略
            flagged = fuse(
                visual_windows, text_verdicts, self.categories,
                min_confidence=min_conf, top_k=top_k,
            )
            action = decide(flagged, self.policy_config)

            return Report(
                video=str(video_path),
                duration=round(duration, 2),
                action=action,
                categories=flagged,
                transcript=transcript.strip(),
                subtitle=subtitle.strip(),
                window_count=len(visual_windows),
                text_matches=text_matches,
            )
        finally:
            import shutil
            shutil.rmtree(work_dir, ignore_errors=True)

    # ------------------------------------------------------------------
    # 文本
    # ------------------------------------------------------------------
    def process_text(self, text: str) -> Report:
        min_conf = float(self.fusion_cfg.get("min_confidence", 0.3))
        text_verdicts, text_matches = self.text_detector.detect(text, source="文本")
        flagged = fuse([], text_verdicts, self.categories, min_confidence=min_conf, top_k=3)
        action = decide(flagged, self.policy_config)
        return Report(
            video="<text>",
            duration=0.0,
            action=action,
            categories=flagged,
            transcript=text,
            window_count=0,
            text_matches=text_matches,
        )
