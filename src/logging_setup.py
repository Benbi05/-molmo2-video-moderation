"""统一日志：终端友好输出，老师运行时能看清每一步。"""
from __future__ import annotations

import logging
import sys

_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
_DATE_FORMAT = "%H:%M:%S"


def setup_logging(verbose: bool = False) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format=_FORMAT,
        datefmt=_DATE_FORMAT,
        stream=sys.stdout,
    )
    # 降低第三方库噪音
    for noisy in ("urllib3", "faster_whisper", "transformers", "torch"):
        logging.getLogger(noisy).setLevel(logging.WARNING)
