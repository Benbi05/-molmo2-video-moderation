# 基于 Molmo2 的视频内容审核系统

**项目地址**：https://github.com/Benbi05/-molmo2-video-moderation

一个基于开源多模态模型 **Molmo2** 的视频审核系统，检测 **暴力 / 仇恨言论 / 色情 / 自残自杀 / 香烟出镜** 等有害内容，输出带证据（时间戳 + 描述 + 敏感词）的审核结论。

- **模型**：`allenai/Molmo2-4B`（INT4 量化，适配 8GB 显存）
- **模态**：画面（VLM）+ 语音（ASR）+ 字幕/文本（敏感词匹配）
- **语言**：中文为主
- **入口**：`python run.py` 一键运行

---

## 快速开始

```bash
# 1) 安装依赖（首次）
pip install -r requirements.txt

# 2) 一键运行（无参：依次审核 dataset/unclassified/ 下全部待审核视频，汇总为 output/unclassified_report.xlsx）
python run.py

# 审核单个视频（结果同时保存为 output/<名称>.json 与 output/<名称>.xlsx 表格）
python run.py --video path/to/video.mp4

# 指定结果表格路径
python run.py --video path/to/video.mp4 --table result.xlsx

# 批量审核目录（汇总到一份 output/batch_report.xlsx）
python run.py --dir dataset/safe

# 单测文本分支（仇恨言论/色情文本）
python run.py --text "你们这些外地人都是废物，赶紧滚出去"

# 无 GPU / 无模型时演示完整流程
python run.py --mock
```

> 首次运行若检测到 CUDA，会自动下载 Molmo2-4B（INT4）并缓存；**无 GPU 或下载失败会自动回退占位模型**，流程永远能跑通、不崩。

## 运行结果示例

`python run.py --text "看看这些裸照"` 会输出：

```
============================================================
审核对象：<text>
时长：0.0s   窗口数：0
处置结论：拦截
------------------------------------------------------------
命中类别：
  [色情/淫秽] 严重度=high  置信度=0.65
      @ 0.0s  文本命中敏感词："裸照"
------------------------------------------------------------
敏感词命中：
  [sexual] 裸照（high）
============================================================
```

同时落盘 `output/*.json`（完整结构化报告）与 `output/*.xlsx`（Excel 审核结果表，含 4 个工作表：审核结论 / 类别判定明细 / 敏感词命中 / 文本内容；`--table` 可指定表格路径，`--dir` 批量模式输出一份 `batch_report.xlsx`）。

## 项目结构

```
run.py                     # ★ 验收入口
configs/                   # 模型 / 分类体系 / 流水线参数（数据驱动）
src/
├── pipeline.py            # 流水线编排
├── ingest/                # 视频定位与校验
├── preprocess/            # 抽帧 / 抽音频 / 抽字幕 / 分块
├── detect/                # 视觉(VLM) / 语音(ASR) / 文本(敏感词) 三路
├── models/                # Molmo2 客户端 + stub 兜底
├── fuse/                  # 三路融合
├── policy/                # score→action 策略
└── report/                # 报告生成
dataset/                   # ★ 数据集（见 dataset/README.md）
docs/figures/              # 图示：运行架构图 + 模型运用图（SVG 矢量 / PNG）
scripts/                   # 生成安全样本 / 搜集公开样本 / 评测
tests/                     # 单元测试（unittest，无需 GPU）
```

## 硬件与模型

| 显存 | 建议 |
| --- | --- |
| 8GB（GTX 4060 Laptop） | Molmo2-4B + INT4（默认；视觉塔保留 fp16 不量化） |
| ≥48GB | 可切 Molmo2-8B |

切换模型只改 `configs/model.yaml` 的 `model.id` 与 `model.quantization`。

> 真机依赖：`torch>=2.6` + `transformers>=4.57` + `bitsandbytes`（CUDA 版 torch）。视觉塔在 4bit 模式下通过 `llm_int8_skip_modules=["vision_backbone"]` 跳过量化——Molmo2 的 vision backbone 用 `patch_embedding.weight.dtype` 推断激活 dtype，量化后该权重为 uint8 会导致 LayerNorm 报错。Molmo2-4B 权重约 19.4GB，首次运行自动下载；国内网络可设 `HF_ENDPOINT=https://hf-mirror.com`，已缓存时设 `HF_HOME=<缓存目录>` + `HF_HUB_OFFLINE=1` 离线运行（D 盘实测：加载约 40s，单个 8 帧窗口推理约 40s）；也可直接在 `configs/model.yaml` 中配置 `model.cache_dir` 与 `model.offline`，`run.py` 启动时会自动设置对应的 HuggingFace 环境变量（缓存目录存在时生效），无需手工 export。

## 测试与评测

```bash
# 单元测试（纯 Python，无需 GPU）
python -m unittest discover -s tests -t .

# 文本分支评测（precision/recall/F1）
python scripts/eval.py

# 生成安全样本视频（负样本）
python scripts/make_safe_samples.py

# 从 Wikimedia Commons 拉取公开 CC/公有领域样本（幂等，来源见 dataset/SOURCES.md）
python scripts/fetch_samples.py
```

## 数据集

数据集全部采用**合法合规的替代/模拟方案**，不含真实血腥或真实色情内容，详见 [dataset/README.md](dataset/README.md)。

## 许可与合规

- Molmo2 权重为 Apache-2.0；商用部署前请复核其训练数据条款（部分数据集仅学术/非商用）。
- 本项目不生成、不采集真实血腥与真实色情内容；评测用"模拟/边界"数据。
