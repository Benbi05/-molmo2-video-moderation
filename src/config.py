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
