"""测试路径引导：确保 `from src...` 可用，无论从哪个目录跑测试。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
