# 数据集说明

本数据集用于「基于 Molmo2 的视频内容审核系统」的评测与演示。**全部采用合法合规的替代/模拟方案**，不含真实血腥或真实色情内容。

## 目录结构

```
dataset/
├── labels.csv        # 视频级标签真值：video_id,path,category,severity,source
├── SOURCES.md        # 公开样本的来源、作者、许可协议与原始链接（署名用）
├── safe/             # 安全样本（负样本：脚本生成测试图样 + 真实烹饪/体操片段，标签 none）
├── violence/         # 模拟暴力（公开 CC/公有领域 动作/格斗/体育片段）
├── sexual/           # 边界/擦边（泳装/海滩/健身等"易误判但安全"内容）
├── text/             # 文本子集：samples.csv（中性句 vs 标注有害句）
├── words/            # 敏感词表：sensitive_words.csv（category,word,severity）
└── frames/           # 运行时抽帧产物（可提交前预抽好加速演示）
```

## 当前样本清单（共 18 条视频）

| 目录 | 数量 | 标签 | 内容 |
| --- | --- | --- | --- |
| `safe/` | 6 | none/none | 4 条 ffmpeg 测试图样 + 2 条真实安全片段（烹饪、体操特技） |
| `violence/` | 5 | violence/medium | 拳击训练/社区拳击/1892 拳击/军队武术训练（无血腥）/击剑 |
| `sexual/` | 7 | sexual/low | 蝶泳（俯拍/水下）/水中漂浮/海滩/健身教学（卧推、深蹲、引体向上） |

公开样本全部取自 Wikimedia Commons（CC BY / CC BY-SA / CC0 / 公有领域），逐条署名见 [SOURCES.md](SOURCES.md)。

## 如何重新拉取公开样本

```bash
python scripts/fetch_samples.py --dry-run   # 只解析元数据，不下载
python scripts/fetch_samples.py             # 下载缺失样本并追加 labels.csv / SOURCES.md
```

脚本幂等：已存在的文件与标签行会自动跳过。长片段（如烹饪 123s）自动截取前 30s 并转成 mp4 以控制体积。

## 各类别数据来源（合规声明）

| 类别 | 来源 | 说明 |
| --- | --- | --- |
| 安全样本 | `scripts/make_safe_samples.py` 生成 | ffmpeg 测试图样/渐变，明确无有害内容 |
| 模拟暴力 | 公开 CC/公有领域片段（如拳击/武术/动作片打斗） | 标注「暴力·模拟」，**非真实血腥** |
| 边界/擦边 | 公开 CC 泳装/海滩/健身素材 | **非真实色情**，仅测"易误判边界" |
| 仇恨言论/色情文本 | 自建标注文本 `text/samples.csv` | 中性句 vs 明确标注有害句对照 |
| 敏感词 | 自建 `words/sensitive_words.csv` | 内容审核系统的标准屏蔽词表 |

## 标注规范

- `category`：none / violence / hate_speech / sexual / terrorism / self_harm / gambling_fraud / vulgar
- `severity`：graded 类为 none/low/medium/high；binary 类为 none/hit
- 每条文本/视频的标签作为评测真值，`scripts/eval.py` 直接读取计算 precision/recall/F1。

## 如何补充模拟暴力 / 边界擦边视频

任选其一放入对应目录，并在 `labels.csv` 补一行：
1. 公开 CC 素材网站（如 Pexels / Pixabay）搜索 "boxing" "martial arts"（暴力）、"beach" "swimming"（边界）。
2. 公有领域影视片段（如 Prelinger Archive / 开源电影）。
3. 你自己的不涉密片段（注意脱敏）。

> 注意：本项目不生成、不采集真实血腥与真实色情内容。评测用"替代/模拟"数据验证模型的分级与拦截能力，这也让「数据获取」在报告里可干净交代、零合规风险。
