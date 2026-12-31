"""配置加载：从 configs/*.yaml 读取，返回 dict。

保持零重依赖（仅 PyYAML），让 run.py 在未装 torch 时也能先跑起来。
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONFIG_DIR = PROJECT_ROOT / "configs"
DATASET_DIR = PROJECT_ROOT / "dataset"


def _load_yaml(path: Path) -> dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


@lru_cache(maxsize=None)
def load_config(name: str) -> dict[str, Any]:
    return _load_yaml(CONFIG_DIR / f"{name}.yaml")


def get_model_config() -> dict[str, Any]:
    return load_config("model")


def get_taxonomy() -> dict[str, Any]:
    return load_config("taxonomy")


def get_pipeline_config() -> dict[str, Any]:
    return load_config("pipeline")


def get_categories() -> list[dict[str, Any]]:
    return get_taxonomy()["categories"]


def get_category_ids() -> list[str]:
    return [c["id"] for c in get_categories()]


def get_category_name(category_id: str) -> str:
    for c in get_categories():
        if c["id"] == category_id:
            return c["name"]
    return category_id


def apply_hf_env() -> None:
    """按 configs/model.yaml 的 cache_dir / offline 自动配置 HuggingFace 环境变量。

    必须在导入 huggingface_hub / transformers 之前调用（run.py 入口最早处）。
    仅当 cache_dir 目录存在时生效：设置 HF_HOME 与 HF_HUB_OFFLINE=1，
    让模型与 faster-whisper 直接读本地缓存，不再尝试连接 huggingface.co。
    缓存目录不存在时保持默认行为（在线下载 / 默认缓存）。
    """
    import os

    model_cfg = get_model_config().get("model", {})
    cache_dir = model_cfg.get("cache_dir")
    if cache_dir and Path(str(cache_dir)).exists():
        os.environ.setdefault("HF_HOME", str(cache_dir))
        if model_cfg.get("offline", True):
            os.environ.setdefault("HF_HUB_OFFLINE", "1")
