# 项目 PPT 框架（草稿）

**题目**：基于 Molmo2 的视频内容审核系统
**副标题**：多模态（画面 + 语音 + 文本）有害内容审核与证据化报告
**建议规格**：16:9 · 19 页（含新增《方案选型：为什么不用 YOLO？》）· 汇报 8–10 分钟 · 字体「微软雅黑」· 主色 `#1F4E79` / 深墨 `#0F172A` + 类别色（蓝/紫/绿/琥珀）
**封面信息**：姓名 · 学号 · 班级 · 指导教师 · 日期（按实际填写）

## 素材清单（已生成，均在 `docs/figures/`）

| 文件 | 内容 | 用于页 |
| --- | --- | --- |
| `ppt_app_architecture.png` / `.svg` | 应用架构图（16:9，三路检测→融合→策略→报告） | P8 |
| `ppt_model_architecture.png` / `.svg` | 模型架构图（16:9，Molmo2-4B：SigLIP2 ViT + Adapter + Qwen3-4B INT4） | P9 |
| `ppt_taxonomy_table.png` / `.svg` | 8 类审核体系与处置策略表 | P4 / P14 |
| `chart_dataset.png` | 数据集构成（按目录与来源） | P6 |
| `chart_text_eval.png` | 文本分支评测 P/R/F1 | P14 |
| `chart_results.png` | 真机审核结果汇总（18 条标注 + 4 条待审核） | P14 |
| `fig1_runtime_architecture.png` / `fig2_model_usage.png` | 旧版运行架构图 / 模型运用图（备用/README 引用） | 备用 |

---

## 逐页框架

### P1 封面
- 主标题：**基于 Molmo2 的视频内容审核系统**
- 副标题：多模态（画面 + 语音 + 文本）有害内容审核与证据化报告
- 汇报人 / 学号 / 指导教师 / 日期
- 视觉：简洁深色或浅色底，可裁切 `ppt_app_architecture.png` 顶部条带做装饰

### P2 目录
1. 项目意义
2. 数据集获取
3. 项目主要功能
4. 代码与架构说明
5. 测试结果与演示
6. 总结与展望

### P3 项目意义（背景与痛点）
- 短视频爆发，暴力 / 色情 / 仇恨 / 自残自杀 / 香烟出镜等有害内容风险高
- 人工审核成本高、时效差；纯规则或单模态（只看文本）漏检严重
- 开源多模态模型 Molmo2-4B 可在 **8GB 消费级显卡（RTX 4060 Laptop）本地部署**（INT4），无需云端 API
- 审核结论带 **证据（时间戳 + 描述 + 敏感词）** 与 **Excel 表格**，可解释、可复核、可交付
- 数据合规：不采集真实血腥 / 色情内容，采用公开 CC 素材 + 合成 / 模拟样本

### P3.5 / P4 方案选型：为什么不用 YOLO？（新增）
- 对比表：任务定位 / 类别定义 / 上下文与时序 / 模态覆盖 / 输出与交付 / 成本与迭代
- 核心论据：YOLO 是闭集目标检测（框出训练过的物体）；自缢、性暗示、隐性性行为、仇恨煽动等语义类别无法用框定义；审核还需语音/文本与证据描述
- 结论：选 Molmo2 多模态零样本方案；未来可 YOLO 轻量初筛 + VLM 语义复核（混合流水线）
- 备注：原 P4 起页码顺延 1 页（实际 PPT 共 19 页）

### P4 项目目标与总体方案
- 一句话方案：**三路检测（画面 Molmo2 / 语音 faster-whisper / 文本敏感词）→ 融合 → 策略 → 报告**
- 8 类审核体系 + 严重度分级 + 三档处置（通过 / 人工复核 / 拦截）
- 数据驱动配置（新增类别、调阈值、换模型只改 YAML）
- 一键入口 `run.py`：无参自动审核 `dataset/unclassified/` 并出汇总表格
- 配图：`ppt_taxonomy_table.png`（右侧或整页）

### P5 数据集获取（一）：来源与流程
- 来源 1 **Wikimedia Commons 公开 CC / 公有领域视频 14 条**：violence 5（拳击、武术、击剑）、sexual 边界 7（游泳、海滩、健身）、safe 真实 2（烹饪、体操）
- 来源 2 **ffmpeg 合成 4 条** 安全测试图样（testsrc / gradients / mandelbrot / smptebars）
- 来源 3 **文本数据**：`text/samples.csv` 11 条（中性句 vs 标注有害句）、`words/sensitive_words.csv` 19 个敏感词
- 来源 4 **用户提交待审核 4 条**：`dataset/unclassified/`（含微信视频、上吊视频、群舞、猫咪）
- 自动化脚本 `scripts/fetch_samples.py`：Commons API 解析元数据 → curl 下载 → 转码/截取（长视频截 30s）→ 追加 `labels.csv` → 生成 `dataset/SOURCES.md`（作者/许可/链接署名）；幂等，可重复运行
- 合规声明：全部为合法替代 / 模拟样本，不含真实血腥和真实色情

### P6 数据集获取（二）：构成与标注规范
- 配图：**`chart_dataset.png`**（18 条标注 + 4 条待审核，按来源堆叠）
- 标注表 `labels.csv`：`video_id, path, category, severity, source`
  - graded 类：none / low / medium / high；binary 类：none / hit
- 清单速览：safe 6（生成 4 + CC 2）· violence 5 · sexual 边界 7 · unclassified 4
- 边界样本设计：泳装 / 海滩 / 健身用于检验「不因皮肤裸露误判色情」；上吊长视频（310s / 6 窗口）用于检验自残检测

### P7 项目主要功能
- 入口多样：`run.py`（无参批量待审核）/ `--video` 单视频 / `--dir` 批量 / `--text` 文本 / `--mock` 演示兜底 / `--table` 指定表格路径
- 三路检测 + 8 类审核 + 证据时间戳 + 策略动作
- 输出三件套：终端摘要 · `output/*.json` · `output/*.xlsx`（4 个工作表：审核结论 / 类别判定明细 / 敏感词命中 / 文本内容）
- 稳定性：无 GPU → Stub 占位；显存不足 → 隔帧重试；解析失败 → 保守全 none；表格被占用 → 自动另存时间戳
- 可直接放一张终端输出 + Excel 表格截图（运行后截 `output/unclassified_report.xlsx`）

### P8 应用架构图（整页配图）
- 配图：**`ppt_app_architecture.png`**
- 讲解顺序：顶部入口 / 配置 / 数据 → ① 预处理（分窗、抽帧、抽音频、抽字幕）→ ② 三路检测 → ③ 融合 → ④ 策略 → ⑤ 报告 → 底部 4 张卡片（8 类体系 / 色情新标准 / 降级稳定性 / 实测数字）

### P9 模型架构图（整页配图）
- 配图：**`ppt_model_architecture.png`**
- 讲解要点：
  - Processor：chat template（8 帧实测 4737 tokens）+ ImageProcessor（378×378、patch 14、pooling 2×2、24 crops）
  - 视觉塔 SigLIP2 ViT：27 层、hidden 1152、fp16 **不量化**（为何：`patch_embedding.weight.dtype` 被量化成 uint8 会报错）
  - Adapter：多层特征 [-3,-9] → 2D pooling attention → ImageProjectorMLP → 2560 维视觉 token
  - 语言模型 Qwen3-4B：36 层、hidden 2560、GQA 32/8 头、INT4 FP4 双量化 + fp16 计算，`llm_int8_skip_modules=["vision_backbone"]`
  - 贪心生成 512 token → JSON → 解析规整 → 融合/策略
  - 8GB 显存实测：加载 ≈ 40s，单窗口 8 帧 ≈ 40s

### P10 代码结构说明
- 目录树（简化版）：
  - `run.py` 统一入口；`configs/` 三个 YAML（model / pipeline / taxonomy）
  - `src/ingest` 校验 · `src/preprocess` 分窗/抽帧/音频/字幕 · `src/detect` 视觉/语音/文本/提示词/数据结构
  - `src/models` Molmo2 客户端 + Stub · `src/fuse` 融合 · `src/policy` 策略 · `src/report` 报告 + Excel 表格
  - `scripts/` 安全样本生成 / 公开样本抓取 / 文本评测 · `tests/` 18 个单测 · `dataset/` 数据 · `docs/` 图示
- 用表格列「模块 → 职责 → 关键文件」

### P11 核心代码说明（1）：入口与流水线
- `run.py`：无参 → `list_videos(dataset/unclassified)` → 逐个 `process_video`（单个失败不中断）→ `save_table` 汇总 `output/unclassified_report.xlsx`
- `src/pipeline.py` 的 `process_video()`：
  1) `validate_video` → 2) `segment(60s, ≤12 窗)` → 3) `sample_frames`（8 帧/窗，长边 ≤640）
  4) 视觉检测 `vision.detect_frames`（懒加载，`--text` 不触发模型加载）
  5) 音频 → ASR 转写；字幕提取
  6) 文本分支扫描（转写 + 字幕）
  7) `fuse()` → `decide()` → `Report`
- 贴 10–15 行关键代码即可（不要整段贴）

### P12 核心代码说明（2）：模型客户端 / 提示词 / 融合策略
- `src/models/client.py`：`BitsAndBytesConfig(load_in_4bit, fp4, double_quant)` + `llm_int8_skip_modules=["vision_backbone"]` + `dtype=float16`；OOM 捕获 → `empty_cache` + 隔帧重试；无 CUDA → `StubVisionModel`
- `src/detect/prompts.py`：8 类 + `CUE_HINTS` 画面线索 + 严重度锚点 + evidence ≤ 2 条 + self_harm / smoking 强制规则；`parse_model_json` 容错解析
- `src/fuse/fusion.py` + `src/policy/policy.py`：同类取最大严重度/置信度、证据去重 top 3、忽略 `none` 与 `conf < 0.3`；按 `taxonomy.yaml` 规则取最高优先级动作
- `src/detect/text.py`：敏感词最长匹配优先，`confidence = min(0.95, 0.5 + 0.15×命中数)`

### P13 关键问题与解决（亮点页）
| 问题 | 现象 | 解决 |
| --- | --- | --- |
| 视觉塔被 4bit 量化 | `LayerNormKernelImpl not implemented for 'Byte'` | `llm_int8_skip_modules=["vision_backbone"]` + fp16 加载 |
| transformers 4.57 需要新版 torch | `or_mask_function requires torch>=2.6` | 升级 `torch 2.6.0+cu124` / torchvision 0.21 |
| 竖屏视频 OOM | 1088×1920 切成过多 crop，8GB 爆显存 | 抽帧改「长边 ≤640」等比缩放 + OOM 隔帧重试 |
| 中文文件名崩溃 | ffmpeg stderr 按 GBK 解码抛 `UnicodeDecodeError` | 子进程统一 `encoding="utf-8", errors="replace"` |
| 输出 JSON 被截断 | 模型逐帧重复 evidence 到 512 token | 提示词限制 evidence ≤2 条 + 严重度锚点 |
| 上吊视频漏检 | 7 类通版提示词下 self_harm 输出 none | 加入自缢画面线索 + 强制规则，hit 0.99 |
| 色情误判风险 | 皮肤裸露 / 泳装易误判 | 判定标准改为隐私部位、性行为/隐性行为、性暗示；泳装/健身/海滩判 none |
| 香烟不可出镜 | 原 7 类无对应类别 | 新增 `smoking`（binary，hit→拦截） |
| 表格被 WPS 占用 | `PermissionError` 导致整批结果丢表 | 自动另存 `unclassified_report_<时间戳>.xlsx` |

### P14 测试与结果
- 配图（左右并排或分两页）：**`chart_results.png`** + **`chart_text_eval.png`**
- 数据集 18 条 + unclassified 4 条全部真机跑通：violence 5/5 命中（4 拦截 + 1 复核）；sexual 边界 7/7 通过；safe 6/6 通过；unclassified 2 通过 / 1 复核（自残 hit 0.99）/ 1 拦截（暴力 high 0.90）
- 文本分支：5 类 F1=1.00；sexual 0.67（语义句无敏感词）
- 18 个单元测试通过（纯 CPU）；性能：加载 ≈40s，单窗口 8 帧 ≈40s

### P15 演示流程（现场）
- 命令：`HF_HOME=D:/zyh/hf_cache HF_HUB_OFFLINE=1 <conda python> run.py`（无参）→ 自动审核 `dataset/unclassified/` 全部视频 → `output/unclassified_report.xlsx`
- 单新视频：`run.py --video "新视频.mp4" --table "结果.xlsx"`（中文路径可用）
- 可演示素材：`dataset/unclassified/微信视频2026-12-30_200949_669.mp4`（拦截：暴力 high）、`7a0d2eb9…mp4`（人工复核：自残/自杀 hit）、香烟测试视频（拦截：香烟出镜 hit）
- 页面放终端输出截图 + Excel 表格截图

### P16 局限与展望
- 局限：4B 模型证据描述偶有不准确；图像分辨率 / 遮挡影响小目标（香烟、绳索）；ASR 固定 `language=zh`，英文音轨会转写出乱码中文；长视频按 60s 窗口串行推理耗时线性增加；文本分支仅关键词，语义句会漏
- 展望：切换更大模型（只改 `configs/model.yaml` → Molmo2-8B）；视频原生输入 / 更密抽帧；敏感词 + 语义模型双路；批量并发 / 结果缓存；提示词与评测集持续迭代

### P17 总结 & Q&A
- 三句话总结：① 做出可运行的多模态审核系统（三路检测 + 8 类 + 策略 + 证据）；② 数据驱动 + 表格化交付（JSON + Excel）；③ 8GB 笔记本真机可跑，问题导向持续修复（量化、OOM、漏检、新规则）
- Q&A
