# -*- coding: utf-8 -*-
"""生成项目汇报 PPT（18 页，16:9），每页带重庆大学水印。"""
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
from lxml import etree
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

ROOT = Path(__file__).resolve().parent.parent
FIG = ROOT / "docs" / "figures"
ASSETS = ROOT / "docs" / "assets"
LOGO = str(ASSETS / "cqu_logo.png")
WM = str(ASSETS / "cqu_watermark.png")
WM_FAINT = str(ASSETS / "cqu_watermark_faint.png")
OUT = ROOT / "docs" / "基于Molmo2的视频内容审核系统_项目汇报.pptx"

INK, BODY, MUTED, LIGHT = "0F172A", "334155", "64748B", "94A3B8"
PRIMARY, PURPLE, TEAL, GREEN, AMBER, RED = "0D2E8B", "5B21B6", "0F766E", "166534", "B45309", "B91C1C"
CARD, BORDER, SOFT = "F8FAFC", "E2E8F0", "F1F5F9"
ALIGN = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}
ANCHOR = {"top": MSO_ANCHOR.TOP, "middle": MSO_ANCHOR.MIDDLE, "bottom": MSO_ANCHOR.BOTTOM}
TOTAL = 19


def rgb(h):
    return RGBColor.from_string(h)


def set_font(run, size=14, bold=False, color="334155", latin="Microsoft YaHei", ea="Microsoft YaHei"):
    f = run.font
    f.size = Pt(size)
    f.bold = bold
    f.color.rgb = rgb(color)
    f.name = latin
    rPr = run._r.get_or_add_rPr()
    for tag, face in (("a:ea", ea), ("a:cs", latin)):
        el = rPr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rPr, qn(tag))
        el.set("typeface", face)


def add_text(slide, x, y, w, h, paras, anchor="top", margins=(0.02, 0.02, 0.02, 0.02)):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(margins[0])
    tf.margin_top = tf.margin_bottom = Inches(margins[1])
    tf.vertical_anchor = ANCHOR[anchor]
    first = True
    for p in paras:
        if isinstance(p, str):
            p = {"text": p}
        para = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        if "align" in p:
            para.alignment = ALIGN[p["align"]]
        if "space_after" in p:
            para.space_after = Pt(p["space_after"])
        if "space_before" in p:
            para.space_before = Pt(p["space_before"])
        if "line_spacing" in p:
            para.line_spacing = p["line_spacing"]
        items = p.get("runs") or [(p.get("text", ""), {})]
        for text, st in items:
            run = para.add_run()
            run.text = text
            set_font(run, st.get("size", p.get("size", 14)), st.get("bold", p.get("bold", False)),
                     st.get("color", p.get("color", BODY)), st.get("font", p.get("font", "Microsoft YaHei")),
                     st.get("ea", "Microsoft YaHei"))
    return tb


def rect(slide, x, y, w, h, fill="FFFFFF", line=None, rounded=True, radius=0.08, line_w=1.0):
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        shp.adjustments[0] = radius
    shp.fill.solid()
    shp.fill.fore_color.rgb = rgb(fill)
    if line:
        shp.line.color.rgb = rgb(line)
        shp.line.width = Pt(line_w)
    else:
        shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def header(slide, title, subtitle=None):
    add_text(slide, 0.55, 0.26, 12.25, 0.62, [{"text": title, "size": 25, "bold": True, "color": INK}], anchor="middle")
    bar = rect(slide, 0.57, 0.93, 0.72, 0.055, fill=PRIMARY, rounded=False)
    if subtitle:
        add_text(slide, 0.55, 1.03, 12.25, 0.36, [{"text": subtitle, "size": 12.5, "color": MUTED}])


def footer(slide, idx=None):
    page = idx if idx is not None else len(prs.slides)
    slide.shapes.add_picture(WM, Inches(12.2), Inches(6.6), Inches(0.75), Inches(0.75))
    add_text(slide, 0.55, 7.04, 7.0, 0.28,
             [{"text": "基于 Molmo2 的视频内容审核系统 · 重庆大学 · github.com/Benbi05/-molmo2-video-moderation", "size": 9, "color": LIGHT}])
    add_text(slide, 10.8, 7.04, 1.2, 0.28,
             [{"text": f"{page:02d} / {TOTAL:02d}", "size": 9, "color": LIGHT, "align": "right"}])


def new_slide(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])


def code_block(slide, x, y, w, h, lines, size=10.5, color="E2E8F0"):
    rect(slide, x, y, w, h, fill="0F172A", line=None, radius=0.04)
    add_text(slide, x + 0.16, y + 0.12, w - 0.3, h - 0.2,
             [{"text": ln, "size": size, "color": color, "font": "Consolas", "line_spacing": 1.18}
              for ln in lines])


def chip(slide, x, y, w, h, label, fill, line, color, size=11.5):
    rect(slide, x, y, w, h, fill=fill, line=line, radius=0.5)
    add_text(slide, x, y, w, h, [{"text": label, "size": size, "bold": True, "color": color, "align": "center"}],
             anchor="middle")


prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

# ===========================================================================
# P1 封面
# ===========================================================================
s = new_slide(prs)
rect(s, 0, 0, 0.2, 7.5, fill=PRIMARY, rounded=False)
s.shapes.add_picture(WM_FAINT, Inches(7.35), Inches(0.55), Inches(5.7), Inches(5.7))
s.shapes.add_picture(LOGO, Inches(11.55), Inches(5.55), Inches(1.25), Inches(1.25))
add_text(s, 0.95, 1.25, 9.5, 0.4, [{"text": "多模态内容安全 · 课程项目汇报", "size": 14, "bold": True, "color": PRIMARY}])
add_text(s, 0.95, 1.75, 11.0, 1.0, [{"text": "基于 Molmo2 的视频内容审核系统", "size": 40, "bold": True, "color": INK}])
add_text(s, 0.95, 2.88, 10.5, 0.5, [{"text": "多模态（画面 + 语音 + 文本）有害内容审核与证据化报告", "size": 18, "color": BODY}])
rect(s, 0.97, 3.62, 1.7, 0.06, fill=PRIMARY, rounded=False)
info = [
    ("汇报人", "____________"),
    ("学　号", "____________"),
    ("指导教师", "____________"),
    ("日　期", "2026 年 12 月"),
]
for i, (k, v) in enumerate(info):
    yy = 4.25 + i * 0.46
    add_text(s, 0.97, yy, 0.9, 0.36, [{"text": k, "size": 13, "bold": True, "color": MUTED}])
    add_text(s, 1.9, yy, 3.6, 0.36, [{"text": v, "size": 13.5, "color": BODY}])
add_text(s, 0.95, 6.72, 6.0, 0.32, [{"text": "重庆大学 · CHONGQING UNIVERSITY", "size": 10, "color": LIGHT}])
add_text(s, 0.95, 7.0, 10.0, 0.3, [{"text": "项目地址：https://github.com/Benbi05/-molmo2-video-moderation", "size": 10.5, "color": PRIMARY, "bold": True}])

# ===========================================================================
# P2 目录
# ===========================================================================
s = new_slide(prs)
header(s, "目录", "CONTENTS")
items = [
    ("01", "项目意义", "背景、痛点与项目目标", PRIMARY),
    ("02", "数据集获取", "公开素材、合成样本与标注规范", TEAL),
    ("03", "项目主要功能", "三路检测、8 类审核与表格报告", PURPLE),
    ("04", "代码与架构说明", "流水线、模型与核心代码", GREEN),
    ("05", "测试结果与演示", "数据集与待审核视频实测", AMBER),
    ("06", "总结与展望", "局限、改进方向与 Q&A", RED),
]
for i, (num, t, desc, col) in enumerate(items):
    cx = 0.65 + (i % 2) * 6.25
    cy = 1.55 + (i // 2) * 1.62
    rect(s, cx, cy, 6.0, 1.38, fill=CARD, line=BORDER, radius=0.08)
    add_text(s, cx + 0.22, cy + 0.22, 0.95, 0.9, [{"text": num, "size": 30, "bold": True, "color": col}], anchor="middle")
    add_text(s, cx + 1.25, cy + 0.24, 4.5, 0.45, [{"text": t, "size": 18, "bold": True, "color": INK}])
    add_text(s, cx + 1.25, cy + 0.76, 4.55, 0.4, [{"text": desc, "size": 12, "color": MUTED}])
footer(s)

# ===========================================================================
# P3 项目意义
# ===========================================================================
s = new_slide(prs)
header(s, "项目意义：为什么做多模态视频审核",
       "有害内容风险 × 人工审核瓶颈 × 开源多模态模型本地化的可行方案")
bullets = [
    ("内容风险持续增长：", "短视频爆发，暴力、色情、仇恨言论、自残自杀、香烟出镜等有害内容风险高，平台与课程场景都需要自动化把关。"),
    ("人工与规则审核的瓶颈：", "海量视频逐条人工复核成本高、时效差；纯关键词或单模态规则只看文字，漏掉画面与语音中的有害信息。"),
    ("开源多模态本地化：", "Molmo2-4B 以 INT4 量化部署在 8GB 消费级显卡（RTX 4060 Laptop）上，无需云端 API，数据不出本机。"),
    ("可解释、可交付：", "每条结论附「时间戳 + 描述 + 敏感词」证据，并自动导出 JSON 与 Excel 表格，便于复核与归档。"),
    ("数据合规：", "不采集真实血腥与真实色情内容，采用公开 CC 素材 + 合成 / 模拟样本。"),
    ("为什么不用 YOLO：", "YOLO 是闭集目标检测器，自缢、性暗示、隐性性行为、仇恨煽动等语义类别无法用框定义；审核还需语音 / 文本与证据描述 → 选用 Molmo2 多模态零样本方案（下页对比）。"),
]
paras = []
for lead, body in bullets:
    paras.append({"runs": [("▍ ", {"color": PRIMARY, "bold": True, "size": 13}),
                           (lead, {"bold": True, "color": INK, "size": 14}),
                           (body, {"color": BODY, "size": 13.5})], "space_after": 13, "line_spacing": 1.16})
add_text(s, 0.62, 1.6, 7.65, 5.2, paras)
# 右侧 2x2 指标卡
stats = [("8 类", "有害内容审核类别\n（含新增香烟出镜）", PRIMARY),
         ("3 路", "画面 + 语音 + 文本\n三路检测融合", TEAL),
         ("8 GB", "RTX 4060 Laptop\n本地 INT4 推理", PURPLE),
         ("≈40 s", "单窗口 8 帧\n模型推理耗时", GREEN)]
for i, (big, small, col) in enumerate(stats):
    cx = 8.62 + (i % 2) * 2.08
    cy = 1.62 + (i // 2) * 1.78
    rect(s, cx, cy, 1.92, 1.62, fill=CARD, line=BORDER, radius=0.1)
    add_text(s, cx + 0.14, cy + 0.16, 1.7, 0.55, [{"text": big, "size": 26, "bold": True, "color": col}])
    add_text(s, cx + 0.14, cy + 0.78, 1.7, 0.75,
             [{"text": ln, "size": 10.5, "color": MUTED, "line_spacing": 1.05} for ln in small.split("\n")])
rect(s, 8.62, 5.24, 4.0, 1.5, fill="EEF2FF", line="C7D2FE", radius=0.08)
add_text(s, 8.82, 5.38, 3.7, 1.25, [
    {"text": "一句话价值", "size": 11.5, "bold": True, "color": PURPLE, "space_after": 4},
    {"text": "把「一个视频是否安全、哪里不安全、如何处置」变成一份可解释、可复核、可交付的审核报告。", "size": 13, "color": BODY, "line_spacing": 1.15},
])
footer(s)

# ===========================================================================
# P4 方案选型：为什么不用 YOLO？
# ===========================================================================
s = new_slide(prs)
header(s, "方案选型：为什么不用 YOLO？", "内容审核要的是「懂语义、看上下文、给证据」—— YOLO 目标检测解决不了这些")
rows = [
    ("对比维度", "YOLO 目标检测", "本项目：Molmo2 多模态审核"),
    ("任务定位", "闭集目标检测：框出训练过的物体（人、车、刀…）", "开放语义审核：理解有害语义并给出严重度分级"),
    ("类别定义", "每个类别都要大量带框标注并重新训练；自缢、性暗示、隐性性行为、仇恨煽动不是物体，框不出来", "taxonomy + 提示词定义 8 类，零样本直接判断；新增类别只改 YAML / 提示词"),
    ("上下文与时序", "单帧检测，难以区分「拳击训练 vs 暴力袭击」「玩笑 vs 侮辱」", "多帧时序 + 上下文 + 严重度分级（none / low / medium / high / hit）"),
    ("模态覆盖", "仅图像；语音、字幕、文本需另行搭建", "画面 Molmo2 + 语音 faster-whisper + 文本敏感词 三路融合"),
    ("输出与交付", "bbox + 类别 + 置信度，没有审核结论与证据", "处置动作 + 时间戳 / 描述证据 + JSON / Excel 表格，可直接复核"),
    ("成本与迭代", "训练 / 标注成本高；推理快、轻量", "8GB 本地 INT4 可跑（加载 40s、单窗 40s）；改配置即可迭代"),
]
tbl = s.shapes.add_table(len(rows), 3, Inches(0.55), Inches(1.5), Inches(12.25), Inches(4.25)).table
tbl.columns[0].width = Inches(1.65)
tbl.columns[1].width = Inches(4.75)
tbl.columns[2].width = Inches(5.85)
for r, row in enumerate(rows):
    tbl.rows[r].height = Inches(0.46 if r == 0 else 0.63)
    for c, val in enumerate(row):
        cell = tbl.cell(r, c)
        cell.margin_left = cell.margin_right = Inches(0.08)
        cell.margin_top = cell.margin_bottom = Inches(0.03)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.fill.solid()
        if r == 0:
            fill = "1F4E79"
        elif c == 2:
            fill = "EEF2FF"
        else:
            fill = "FFFFFF" if r % 2 else "F8FAFC"
        cell.fill.fore_color.rgb = rgb(fill)
        cell.text_frame.word_wrap = True
        p = cell.text_frame.paragraphs[0]
        run = p.add_run()
        run.text = val
        if r == 0:
            set_font(run, 11.5, bold=True, color="FFFFFF")
        elif c == 0:
            set_font(run, 10.5, bold=True, color=INK)
        elif c == 2:
            set_font(run, 10.5, bold=False, color=PRIMARY)
        else:
            set_font(run, 10.5, bold=False, color=BODY)
rect(s, 0.55, 6.0, 12.25, 0.82, fill="F0FDF4", line="BBF7D0", radius=0.1)
add_text(s, 0.78, 6.0, 11.85, 0.82, [{
    "runs": [("结论：", {"bold": True, "color": GREEN, "size": 12}),
             ("YOLO 适合「找物体」，但内容审核要「懂语义、看上下文、给证据」，因此选用 Molmo2 多模态零样本方案；未来可让 YOLO 做轻量初筛（人脸 / 刀枪等明确目标），再由 VLM 语义复核，形成混合流水线。",
              {"color": BODY, "size": 11.5})]}], anchor="middle")
footer(s)

# ===========================================================================
# P4 项目目标与总体方案
# ===========================================================================
s = new_slide(prs)
header(s, "项目目标与总体方案", "三路检测 → 融合 → 策略 → 报告：把审核结论做成可解释、可交付的结果")
steps = [
    ("01", "三路检测", "画面 Molmo2-4B INT4 · 语音 faster-whisper · 文本敏感词", PRIMARY, "EEF2FF", "C7D2FE"),
    ("02", "融合", "同类别取最大严重度 / 置信度，证据去重 top 3", PURPLE, "F5F3FF", "DDD6FE"),
    ("03", "策略", "taxonomy.yaml 规则 → 通过 / 人工复核 / 拦截", AMBER, "FFFBEB", "FDE68A"),
    ("04", "报告", "终端摘要 + JSON + Excel 表格（4 个工作表）", GREEN, "F0FDF4", "BBF7D0"),
]
for i, (num, t, desc, col, fill, line) in enumerate(steps):
    cx = 0.6 + i * 3.08
    rect(s, cx, 1.58, 2.92, 1.5, fill=fill, line=line, radius=0.08)
    add_text(s, cx + 0.18, 1.7, 2.6, 0.3, [{"text": num, "size": 12, "bold": True, "color": col}])
    add_text(s, cx + 0.18, 1.98, 2.6, 0.4, [{"text": t, "size": 17, "bold": True, "color": INK}])
    add_text(s, cx + 0.18, 2.42, 2.62, 0.6, [{"text": desc, "size": 11, "color": BODY, "line_spacing": 1.08}])
    if i < 3:
        add_text(s, cx + 2.86, 2.06, 0.26, 0.5, [{"text": "›", "size": 24, "bold": True, "color": MUTED, "align": "center"}])
# 左：设计原则
rect(s, 0.6, 3.35, 7.45, 3.3, fill=CARD, line=BORDER, radius=0.06)
add_text(s, 0.82, 3.5, 7.0, 0.36, [{"text": "设计原则", "size": 15, "bold": True, "color": INK}])
principles = [
    ("数据驱动：", "类别 / 严重度 / 处置规则在 configs/taxonomy.yaml；模型与量化在 configs/model.yaml；窗口 / 抽帧 / 阈值在 configs/pipeline.yaml。"),
    ("一键入口：", "python run.py 无参 → 依次审核 dataset/unclassified/ 全部视频 → 汇总 output/unclassified_report.xlsx。"),
    ("可解释决策：", "每条命中附证据（时间戳 + 描述 + 敏感词）；动作优先级 拦截 > 人工复核 > 通过。"),
]
BUL = ("• ", {"color": PRIMARY, "bold": True, "size": 12.5})
ps = []
for lead, body in principles[:2]:
    ps.append({"runs": [BUL, (lead, {"bold": True, "color": INK, "size": 12.5}), (body, {"color": BODY, "size": 12})],
               "space_after": 10, "line_spacing": 1.14})
ps.append({"runs": [BUL, ("8 类审核体系：", {"bold": True, "color": INK, "size": 12.5}),
                    ("violence · hate_speech · sexual · terrorism ·", {"color": BODY, "size": 12})],
           "space_after": 2, "line_spacing": 1.12})
ps.append({"runs": [("    ", {"size": 12}), ("self_harm · gambling_fraud · smoking · vulgar。", {"color": BODY, "size": 12})],
           "space_after": 10, "line_spacing": 1.12})
ps.append({"runs": [BUL, ("可解释决策：", {"bold": True, "color": INK, "size": 12.5}),
                    ("每条命中附证据（时间戳 + 描述 + 敏感词）；动作优先级 拦截 > 人工复核 > 通过。", {"color": BODY, "size": 12})],
           "space_after": 0, "line_spacing": 1.14})
add_text(s, 0.82, 3.95, 7.05, 2.55, ps)
# 右：关键指标
rect(s, 8.25, 3.35, 4.5, 3.3, fill=CARD, line=BORDER, radius=0.06)
add_text(s, 8.47, 3.5, 4.0, 0.36, [{"text": "关键指标", "size": 15, "bold": True, "color": INK}])
stats = [("8 类", "有害内容类别"), ("3 路", "检测模态融合"), ("8 GB", "显存本地可跑"), ("4 表", "Excel 工作簿")]
for i, (big, label) in enumerate(stats):
    cx = 8.47 + (i % 2) * 2.08
    cy = 3.98 + (i // 2) * 1.22
    add_text(s, cx, cy, 1.9, 0.5, [{"text": big, "size": 24, "bold": True, "color": PRIMARY}])
    add_text(s, cx, cy + 0.52, 1.9, 0.3, [{"text": label, "size": 10.5, "color": MUTED}])
footer(s)

# ===========================================================================
# P5 类别体系与处置策略（整页图）
# ===========================================================================
s = new_slide(prs)
s.shapes.add_picture(str(FIG / "ppt_taxonomy_table.png"), Inches(0.55), Inches(0.32), Inches(12.23), Inches(6.2))
footer(s)

# ===========================================================================
# P6 数据集获取（一）
# ===========================================================================
s = new_slide(prs)
header(s, "数据集获取（一）：来源与合规流程",
       "公开 CC 素材 + ffmpeg 合成样本 + 自建文本词表 + 用户待审核：全部合法合规")
sources = [
    ("① Wikimedia Commons 公开素材 · 14 条", TEAL, "E6FFFA", "99F6E4",
     "CC BY / CC BY-SA / 公有领域：violence 5（拳击 / 武术 / 击剑）· sexual 边界 7（游泳 / 海滩 / 健身）· safe 真实 2（烹饪 / 体操）"),
    ("② ffmpeg 合成测试图样 · 4 条", AMBER, "FFFBEB", "FDE68A",
     "testsrc / gradients / mandelbrot / smptebars：明确无有害内容的安全负样本，脚本一键生成"),
    ("③ 自建文本数据 · 11 句 + 19 词", PRIMARY, "EEF2FF", "C7D2FE",
     "text/samples.csv（中性句 vs 标注有害句）· words/sensitive_words.csv（category, word, severity）"),
    ("④ 用户提交待审核 · 4 条", PURPLE, "F5F3FF", "DDD6FE",
     "dataset/unclassified/：微信拳击视频、上吊视频（310s）等，用于现场演示与规则迭代"),
]
for i, (t, col, fill, line, body) in enumerate(sources):
    cy = 1.56 + i * 1.12
    rect(s, 0.6, cy, 6.55, 1.02, fill=fill, line=line, radius=0.08)
    add_text(s, 0.78, cy + 0.08, 6.2, 0.32, [{"text": t, "size": 13, "bold": True, "color": col}])
    add_text(s, 0.78, cy + 0.40, 6.22, 0.58, [{"text": body, "size": 10.5, "color": BODY, "line_spacing": 1.02}])

rect(s, 7.4, 1.58, 5.35, 4.15, fill=CARD, line=BORDER, radius=0.06)
add_text(s, 7.6, 1.72, 5.0, 0.36, [{"text": "归一化流程  scripts/fetch_samples.py", "size": 14.5, "bold": True, "color": INK}])
flow = [
    "1. Commons API 一次请求解析全部元数据（URL / 许可 / 作者）",
    "2. 下载 → 长视频截取 30s 并转码 mp4，控制仓库体积",
    "3. 追加 dataset/labels.csv（video_id, path, category, severity, source）",
    "4. 生成 dataset/SOURCES.md：记录作者、许可、原始链接（满足 CC 署名）",
    "5. 幂等设计：已存在文件与标签自动跳过，可重复运行",
    "6. 标注规范：graded 类 none/low/medium/high；binary 类 none/hit",
]
fs = []
for i, ln in enumerate(flow):
    fs.append({"text": ln, "size": 11.5, "color": BODY, "space_after": 9, "line_spacing": 1.1})
add_text(s, 7.6, 2.16, 5.0, 3.45, fs)

rect(s, 0.6, 6.0, 12.15, 0.72, fill="FFFBEB", line="FDE68A", radius=0.1)
add_text(s, 0.85, 6.0, 11.8, 0.72, [{
    "runs": [("合规声明：", {"bold": True, "color": AMBER, "size": 12}),
             ("不生成、不采集真实血腥与真实色情内容；评测使用「模拟 / 边界」数据，详见 dataset/README.md 与 dataset/SOURCES.md。",
              {"color": BODY, "size": 12})]}], anchor="middle")
footer(s)

# ===========================================================================
# P7 数据集获取（二）：构成与标注
# ===========================================================================
s = new_slide(prs)
header(s, "数据集获取（二）：构成与标注", "18 条标注视频 + 4 条待审核视频 · 视频级标签 + 文本句 + 敏感词表")
rect(s, 0.55, 1.55, 7.7, 4.1, fill="FFFFFF", line=BORDER, radius=0.04)
s.shapes.add_picture(str(FIG / "chart_dataset.png"), Inches(0.7), Inches(1.68), Inches(7.4), Inches(3.7))
rect(s, 8.45, 1.55, 4.3, 4.1, fill=CARD, line=BORDER, radius=0.06)
add_text(s, 8.65, 1.7, 4.0, 0.34, [{"text": "标注与清单", "size": 14.5, "bold": True, "color": INK}])
notes = [
    "• 标注集 18 条：safe 6（生成 4 + 公开 2）、violence 5、sexual 边界 7",
    "• safe → none/none；violence → violence/medium；sexual → sexual/low",
    "• 文本子集 11 句（中性句 vs 标注有害句）+ 敏感词 19 个",
    "• labels.csv：video_id, path, category, severity, source",
    "• 边界样本专门检验「不因皮肤裸露误判色情」",
    "• 待审核 4 条（unclassified/）用于现场一键审核演示",
]
add_text(s, 8.65, 2.12, 3.95, 3.4,
         [{"text": ln, "size": 11.5, "color": BODY, "space_after": 9, "line_spacing": 1.1} for ln in notes])
highlights = [
    ("310s 上吊视频 · 6 窗口", "self_harm hit 0.99 → 人工复核", RED, "FEF2F2", "FECACA"),
    ("香烟测试视频 · 5s", "smoking hit 0.99 → 拦截", AMBER, "FFFBEB", "FDE68A"),
    ("泳装 / 健身边界样本", "sexual none → 不误报", GREEN, "F0FDF4", "BBF7D0"),
]
for i, (t, d, col, fill, line) in enumerate(highlights):
    cx = 0.6 + i * 4.12
    rect(s, cx, 5.88, 3.95, 0.9, fill=fill, line=line, radius=0.1)
    add_text(s, cx + 0.16, 5.96, 3.65, 0.32, [{"text": t, "size": 12, "bold": True, "color": col}])
    add_text(s, cx + 0.16, 6.3, 3.65, 0.32, [{"text": d, "size": 11, "color": BODY}])
footer(s)

# ===========================================================================
# P8 项目主要功能
# ===========================================================================
s = new_slide(prs)
header(s, "项目主要功能", "一个入口、三路检测、8 类审核、证据化输出，并在 8GB 笔记本上稳定运行")
feats = [
    ("一键 / 多种入口", "python run.py 无参：自动审核 dataset/unclassified/ 全部视频并出汇总表；支持 --video / --dir / --text / --mock / --table", PRIMARY, "EEF2FF"),
    ("三路检测 + 8 类审核", "画面 Molmo2-4B INT4 + 语音 faster-whisper + 文本敏感词；8 个类别、严重度分级、三档处置动作", PURPLE, "F5F3FF"),
    ("证据化报告", "终端摘要 + output/*.json + output/*.xlsx：审核结论 / 类别判定明细 / 敏感词命中 / 文本内容 4 个工作表", GREEN, "F0FDF4"),
    ("色情判定新标准", "不以皮肤裸露为标准；隐私部位露出、性行为 / 隐性性行为、性暗示动作才判；泳装、健身、海滩判 none", RED, "FEF2F2"),
    ("香烟不可出镜", "新增 smoking 类别（binary，hit → 拦截）；提示词给出香烟、吸烟动作、点烟、电子烟、烟盒线索", AMBER, "FFFBEB"),
    ("降级与稳定性", "无 GPU → Stub 占位；OOM 隔帧重试；解析失败全 none；表格被占用自动另存；中文路径可用", TEAL, "F0FDFA"),
]
for i, (t, body, col, fill) in enumerate(feats):
    cx = 0.6 + (i % 3) * 4.12
    cy = 1.58 + (i // 3) * 2.68
    rect(s, cx, cy, 3.95, 2.5, fill=fill, line=BORDER, radius=0.07)
    rect(s, cx + 0.22, cy + 0.26, 0.1, 0.42, fill=col, rounded=False)
    add_text(s, cx + 0.42, cy + 0.22, 3.35, 0.46, [{"text": t, "size": 15, "bold": True, "color": INK}])
    add_text(s, cx + 0.24, cy + 0.86, 3.5, 1.45, [{"text": body, "size": 12, "color": BODY, "line_spacing": 1.2}])
footer(s)

# ===========================================================================
# P9 应用架构图（整页图）
# ===========================================================================
s = new_slide(prs)
s.shapes.add_picture(str(FIG / "ppt_app_architecture.png"), Inches(0.667), Inches(0.08), Inches(12.0), Inches(6.75))
footer(s)

# ===========================================================================
# P10 模型架构图（整页图）
# ===========================================================================
s = new_slide(prs)
s.shapes.add_picture(str(FIG / "ppt_model_architecture.png"), Inches(0.667), Inches(0.08), Inches(12.0), Inches(6.75))
footer(s)

# ===========================================================================
# P11 代码结构说明
# ===========================================================================
s = new_slide(prs)
header(s, "代码结构说明", "入口 + 配置 + 8 个 src 模块 + 脚本 / 测试 / 数据 / 文档，结构清晰、职责单一")
rect(s, 0.6, 1.55, 6.15, 5.25, fill="0F172A", line=None, radius=0.04)
tree = [
    ("run.py", "统一入口（无参批量 / 单视频 / 文本 / mock）"),
    ("configs/", "model.yaml · pipeline.yaml · taxonomy.yaml"),
    ("src/", ""),
    (" ├─ ingest/", "视频校验（11 种后缀）"),
    (" ├─ preprocess/", "分窗、抽帧、抽音频、抽字幕"),
    (" ├─ detect/", "vision / asr / text / prompts / schemas"),
    (" ├─ models/", "Molmo2 客户端（INT4）+ Stub 兜底"),
    (" ├─ fuse/", "视觉 + 文本融合（最大严重度 / 去重）"),
    (" ├─ policy/", "score → pass / review / block"),
    (" └─ report/", "render_human / JSON / Excel 表格"),
    ("scripts/", "fetch_samples · make_safe_samples · eval"),
    ("tests/", "18 个单元测试（纯 CPU 可跑）"),
    ("dataset/", "数据 + 词表 + SOURCES.md + unclassified/"),
    ("docs/", "图示（架构图 / 图表 / PPT）"),
]
add_text(s, 0.78, 1.68, 5.8, 0.32, [{"text": "项目目录结构", "size": 12.5, "bold": True, "color": "93C5FD"}])
tps = []
for name, desc in tree:
    runs = [(name, {"font": "Consolas", "color": "E2E8F0", "size": 10.5, "bold": True})]
    if desc:
        runs.append(("  " + desc, {"color": "94A3B8", "size": 10.5}))
    tps.append({"runs": runs, "space_after": 4.5, "line_spacing": 1.02})
add_text(s, 0.78, 2.06, 5.85, 4.6, tps)

# 右侧模块表
rows = [
    ("模块 / 文件", "职责"),
    ("run.py", "统一入口：无参批量审核 unclassified、单视频 / 文本 / mock"),
    ("pipeline.py", "流程编排：预处理 → 三路检测 → 融合 → 策略 → 报告"),
    ("models/client.py", "Molmo2 INT4 加载 / 生成 / OOM 重试 / Stub 兜底"),
    ("detect/prompts.py", "8 类审核提示词 + JSON 解析"),
    ("fuse/ + policy/", "证据融合（最大严重度 / 去重 top3）+ 处置决策"),
    ("detect/text.py", "敏感词最长匹配 + 置信度计算"),
    ("report/table.py", "Excel 导出（4 个工作表，被占用自动另存）"),
]
tbl = s.shapes.add_table(len(rows), 2, Inches(7.0), Inches(1.55), Inches(5.75), Inches(4.9)).table
tbl.columns[0].width = Inches(1.75)
tbl.columns[1].width = Inches(4.0)
for r, (a, b) in enumerate(rows):
    tbl.rows[r].height = Inches(0.58 if r else 0.48)
    for c, val in enumerate((a, b)):
        cell = tbl.cell(r, c)
        cell.margin_left = cell.margin_right = Inches(0.08)
        cell.margin_top = cell.margin_bottom = Inches(0.03)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.fill.solid()
        cell.fill.fore_color.rgb = rgb("1F4E79" if r == 0 else ("FFFFFF" if r % 2 else "F8FAFC"))
        tf = cell.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        run = p.add_run()
        run.text = val
        set_font(run, 11 if r else 11.5, bold=(r == 0 or c == 0), color=("FFFFFF" if r == 0 else (INK if c == 0 else BODY)))
footer(s)

# ===========================================================================
# P12 核心代码说明（1）：入口与流水线
# ===========================================================================
s = new_slide(prs)
header(s, "核心代码说明（1）：入口与流水线", "run.py 无参自动审核 dataset/unclassified/ 并出表；pipeline.py 串起七步主流程")
code_block(s, 0.6, 1.55, 6.35, 5.25, [
    "# run.py —— 无参：依次审核待审核目录，汇总成一份表格",
    "unclassified = list_videos(UNCLASSIFIED_DIR)",
    "if unclassified:",
    "    return _run_unclassified(pipeline, unclassified,",
    "                             out_dir, table_path)",
    "",
    "# _run_unclassified：单个视频失败不中断整批",
    "for i, v in enumerate(videos, start=1):",
    "    try:",
    "        report = pipeline.process_video(v)",
    "    except Exception as e:",
    "        log.error('审核失败，跳过：%s', v.name); continue",
    "    print(render_human(report))",
    "    save_report(report, out_dir / (v.stem + '.json'))",
    "    reports.append(report)",
    "tbl = save_table(reports,",
    "                 out_dir / 'unclassified_report.xlsx')",
], size=10)
rect(s, 7.15, 1.55, 5.6, 5.25, fill=CARD, line=BORDER, radius=0.05)
add_text(s, 7.38, 1.68, 5.15, 0.36, [{"text": "pipeline.py  process_video() 七步", "size": 14.5, "bold": True, "color": INK}])
steps = [
    "① validate_video — 校验存在与格式",
    "② segment(duration, 60s) — 时间窗口，最多 12 个",
    "③ sample_frames — 每窗 8 帧，长边 ≤ 640",
    "④ vision.detect_frames — Molmo2 视觉判定（懒加载，--text 不加载模型）",
    "⑤ extract_audio → faster-whisper 转写（失败跳过）",
    "⑥ extract_subtitle → SRT 转文本；与转写一起进文本分支",
    "⑦ fuse() → decide() → Report（action / categories / transcript / text_matches）",
]
add_text(s, 7.38, 2.12, 5.15, 4.45,
         [{"text": ln, "size": 12, "color": BODY, "space_after": 13, "line_spacing": 1.12} for ln in steps])
footer(s)

# ===========================================================================
# P13 核心代码说明（2）：客户端 · 提示词 · 融合策略
# ===========================================================================
s = new_slide(prs)
header(s, "核心代码说明（2）：模型客户端 · 提示词 · 融合策略", "4 个关键模块，决定了模型能否在 8GB 显存稳定跑出可靠结论")
blocks = [
    ("models/client.py  模型客户端", PRIMARY, "EEF2FF", [
        "• BitsAndBytesConfig(load_in_4bit=True, fp4, double_quant)",
        "• llm_int8_skip_modules=[\"vision_backbone\"]：视觉塔保持 fp16",
        "  （避免 patch_embedding.weight.dtype 变 uint8 报错）",
        "• dtype=torch.float16 · 加载 19.4GB 权重约 40s",
        "• OOM → empty_cache + 隔帧重试；无 CUDA → StubVisionModel",
    ]),
    ("detect/prompts.py  提示词与解析", PURPLE, "F5F3FF", [
        "• 8 类逐项输出 severity / confidence / evidence（≤2 条）",
        "• CUE_HINTS 典型画面线索 + 严重度锚点（拳击=medium、血腥=high）",
        "• 强制规则：上吊/悬吊 → self_harm hit；香烟/吸烟 → smoking hit",
        "• parse_model_json：去 markdown 围栏取 { }；失败返回 {} → 全 none",
    ]),
    ("fuse/fusion.py + policy/policy.py  融合与策略", GREEN, "F0FDF4", [
        "• 忽略 none 与 confidence < 0.3；同类别取最大严重度 / 最大置信度",
        "• 证据去重并最多保留 top 3，按严重度 / 置信度排序",
        "• decide()：读取 taxonomy.yaml 规则表，取最高优先级动作",
        "• 优先级：block（拦截）> review（人工复核）> pass（通过）",
    ]),
    ("detect/text.py  敏感词文本分支", AMBER, "FFFBEB", [
        "• SensitiveWordFilter：sensitive_words.csv 最长匹配优先",
        "• severity 取最高；confidence = min(0.95, 0.5+0.15×命中数)",
        "• 扫描输入：语音转写 + 字幕 + --text 文本",
        "• 输出 CategoryVerdict + text_matches 命中明细",
    ]),
]
for i, (t, col, fill, lines) in enumerate(blocks):
    cx = 0.6 + (i % 2) * 6.1
    cy = 1.55 + (i // 2) * 2.7
    rect(s, cx, cy, 5.93, 2.55, fill=fill, line=BORDER, radius=0.06)
    rect(s, cx + 0.2, cy + 0.24, 0.08, 0.38, fill=col, rounded=False)
    add_text(s, cx + 0.38, cy + 0.2, 5.35, 0.42, [{"text": t, "size": 13.5, "bold": True, "color": INK}])
    add_text(s, cx + 0.22, cy + 0.72, 5.5, 1.75,
             [{"text": ln, "size": 10.8, "color": BODY, "space_after": 4, "line_spacing": 1.1} for ln in lines])
footer(s)

# ===========================================================================
# P14 关键问题与解决
# ===========================================================================
s = new_slide(prs)
header(s, "关键问题与解决", "从「跑不起来」到「真机稳定、规则落地」的 9 个工程问题")
rows = [
    ("问题", "现象", "解决方案"),
    ("视觉塔被 4bit 量化", "LayerNormKernelImpl not implemented for 'Byte'", "llm_int8_skip_modules=[\"vision_backbone\"] + fp16 加载"),
    ("transformers 4.57 需新版 torch", "or_mask_function requires torch >= 2.6", "升级 torch 2.6.0+cu124 / torchvision 0.21"),
    ("竖屏视频 8GB 显存 OOM", "1088×1920 被切成过多 crop，显存爆", "抽帧长边 ≤640 等比缩放 + OOM 隔帧重试 (8→4)"),
    ("中文路径崩溃", "ffmpeg stderr 按 GBK 解码抛 UnicodeDecodeError", "子进程统一 encoding=\"utf-8\", errors=\"replace\""),
    ("输出 JSON 被截断", "模型逐帧重复 evidence 到 512 token", "提示词限制 evidence ≤2 条 + 严重度锚点"),
    ("上吊视频漏检", "7 类通版提示词下 self_harm 输出 none", "加入自缢画面线索 + 强制规则 → hit 0.99"),
    ("色情误判风险", "皮肤裸露 / 泳装容易误判", "改判隐私部位、性行为 / 性暗示；泳装/健身/海滩判 none"),
    ("香烟不可出镜", "原 7 类无对应类别", "新增 smoking 类别（binary，hit → 拦截）"),
    ("表格被 WPS 占用", "PermissionError 导致整批结果丢表", "自动另存 unclassified_report_<时间戳>.xlsx"),
]
tbl = s.shapes.add_table(len(rows), 3, Inches(0.55), Inches(1.5), Inches(12.25), Inches(5.2)).table
tbl.columns[0].width = Inches(2.55)
tbl.columns[1].width = Inches(4.45)
tbl.columns[2].width = Inches(5.25)
for r, row in enumerate(rows):
    tbl.rows[r].height = Inches(0.44 if r == 0 else 0.52)
    for c, val in enumerate(row):
        cell = tbl.cell(r, c)
        cell.margin_left = cell.margin_right = Inches(0.08)
        cell.margin_top = cell.margin_bottom = Inches(0.02)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.fill.solid()
        cell.fill.fore_color.rgb = rgb("1F4E79" if r == 0 else ("FFFFFF" if r % 2 else "F8FAFC"))
        p = cell.text_frame.paragraphs[0]
        cell.text_frame.word_wrap = True
        run = p.add_run()
        run.text = val
        set_font(run, 11.5 if r == 0 else 10.5, bold=(r == 0 or c == 0),
                 color=("FFFFFF" if r == 0 else (INK if c == 0 else BODY)))
footer(s)

# ===========================================================================
# P15 测试与结果
# ===========================================================================
s = new_slide(prs)
header(s, "测试与结果", "18 个单元测试通过 · 数据集 18 条 + 待审核 4 条全部真机跑通")
s.shapes.add_picture(str(FIG / "chart_results.png"), Inches(0.5), Inches(1.5), Inches(6.2), Inches(2.89))
s.shapes.add_picture(str(FIG / "chart_text_eval.png"), Inches(6.95), Inches(1.5), Inches(5.95), Inches(3.17))
kpis = [
    ("violence 5 / 5 命中", "4 条 high → 拦截 · 1 条 medium → 人工复核", RED, "FEF2F2", "FECACA"),
    ("边界 / 负样本 0 误报", "sexual 边界 7/7 通过 · safe 6/6 通过", GREEN, "F0FDF4", "BBF7D0"),
    ("≈ 40 s / 窗口", "模型加载 ≈40s · 单窗口 8 帧推理 ≈40s", PRIMARY, "EEF2FF", "C7D2FE"),
]
for i, (t, d, col, fill, line) in enumerate(kpis):
    cx = 0.55 + i * 4.12
    rect(s, cx, 5.02, 3.95, 1.1, fill=fill, line=line, radius=0.1)
    add_text(s, cx + 0.18, 5.12, 3.6, 0.4, [{"text": t, "size": 15, "bold": True, "color": col}])
    add_text(s, cx + 0.18, 5.56, 3.6, 0.4, [{"text": d, "size": 11, "color": BODY}])
add_text(s, 0.55, 6.32, 12.2, 0.5, [{
    "text": "待审核 4 条：2 通过（群舞 / 猫咪）· 1 人工复核（310s 上吊视频：自残/自杀 hit 0.99）· 1 拦截（微信拳击视频：暴力 high 0.90）",
    "size": 11.5, "color": MUTED}])
footer(s)

# ===========================================================================
# P16 演示流程
# ===========================================================================
s = new_slide(prs)
header(s, "演示流程：新视频 → 审核 → Excel 表格", "运行 run.py 即可开始审核，最后得到一份带 4 个工作表的审核结果表格")
steps = [
    ("1  准备环境", "用 conda 环境的 Python，并设置 HF_HOME / HF_HUB_OFFLINE 指向本地模型缓存", PRIMARY),
    ("2  一键审核", "无参 run.py 审核 dataset/unclassified/ 全部视频；或 --video 指定单个新视频、--table 指定表格路径", TEAL),
    ("3  查看结果", "终端打印处置结论 + 证据时间戳；output/ 下生成 JSON 与 xlsx（审核结论 / 类别判定明细 / 敏感词命中 / 文本内容）", GREEN),
]
for i, (t, d, col) in enumerate(steps):
    cy = 1.58 + i * 1.05
    rect(s, 0.6, cy, 5.6, 0.92, fill=CARD, line=BORDER, radius=0.08)
    add_text(s, 0.78, cy + 0.1, 5.2, 0.34, [{"text": t, "size": 13.5, "bold": True, "color": col}])
    add_text(s, 0.78, cy + 0.43, 5.25, 0.45, [{"text": d, "size": 10.5, "color": BODY, "line_spacing": 1.02}])
code_block(s, 6.45, 1.58, 6.3, 3.0, [
    'cd "c:\\Users\\张宇恒\\Desktop\\molmo2-video-moderation"',
    "export PYTHONIOENCODING=utf-8",
    "export HF_HOME=D:/zyh/hf_cache HF_HUB_OFFLINE=1",
    'PY="D:/zyh/anaconda_envs/envs/pytorch/python.exe"',
    "",
    "# 一键审核 dataset/unclassified/ 全部视频",
    "$PY run.py",
    "",
    "# 单个新视频（中文路径可用）",
    '$PY run.py --video "D:\\视频\\新视频.mp4" \\',
    '         --table "结果.xlsx"',
], size=10.5)
demos = [
    ("微信拳击视频", "暴力 high 0.90 → 拦截", RED, "FEF2F2", "FECACA"),
    ("上吊视频（310s / 6 窗口）", "自残/自杀 hit 0.99 → 人工复核", AMBER, "FFFBEB", "FDE68A"),
    ("香烟测试视频（5s）", "香烟出镜 hit 0.99 → 拦截", PURPLE, "F5F3FF", "DDD6FE"),
]
for i, (t, d, col, fill, line) in enumerate(demos):
    cx = 0.6 + i * 4.12
    rect(s, cx, 5.78, 3.95, 1.0, fill=fill, line=line, radius=0.1)
    add_text(s, cx + 0.16, 5.88, 3.65, 0.34, [{"text": t, "size": 12, "bold": True, "color": col}])
    add_text(s, cx + 0.16, 6.25, 3.65, 0.34, [{"text": d, "size": 11, "color": BODY}])
add_text(s, 6.45, 4.72, 6.3, 0.9, [
    {"text": "演示要点", "size": 12.5, "bold": True, "color": INK, "space_after": 3},
    {"text": "无参运行 → 自动逐个打印结论 → 汇总表格；单个视频损坏 / 格式不支持会跳过记警告，不中断整批。", "size": 11, "color": BODY, "line_spacing": 1.1},
])
footer(s)

# ===========================================================================
# P17 局限与展望
# ===========================================================================
s = new_slide(prs)
header(s, "局限与展望", "如实说明边界，明确下一步改进方向")
rect(s, 0.6, 1.55, 6.0, 5.25, fill="FFFBEB", line="FDE68A", radius=0.06)
add_text(s, 0.85, 1.72, 5.5, 0.4, [{"text": "当前局限", "size": 17, "bold": True, "color": AMBER}])
limits = [
    "4B 模型证据描述偶有不准确（幻觉），需人工复核兜底",
    "低分辨率 / 遮挡时小目标（香烟、绳索）识别受限",
    "ASR 固定 language=zh，英文音轨会转写为乱码中文",
    "长视频按 60s / 窗口串行推理，耗时随窗口数线性增长（最多 12 窗）",
    "文本分支仅关键词匹配，语义型有害句（如“约一下”）会漏检",
    "评测集合规模有限（22 条），边界样本覆盖仍可扩充",
]
add_text(s, 0.85, 2.25, 5.5, 4.4,
         [{"text": "•  " + ln, "size": 13, "color": BODY, "space_after": 14, "line_spacing": 1.15} for ln in limits])

rect(s, 6.75, 1.55, 6.0, 5.25, fill="F0FDF4", line="BBF7D0", radius=0.06)
add_text(s, 7.0, 1.72, 5.5, 0.4, [{"text": "改进展望", "size": 17, "bold": True, "color": GREEN}])
future = [
    "只改 configs/model.yaml 即可切换更大模型（Molmo2-8B 等）",
    "视频原生输入 / 更密抽帧 / 关键帧检测，提升召回",
    "敏感词 + 语义模型双路，补齐语义型文本漏检",
    "批量并发 + 结果缓存，缩短长视频审核耗时",
    "提示词与评测集持续迭代，形成数据闭环",
    "补充香烟 / 自残 / 色情等真实边界样本与外部队列验证",
]
add_text(s, 7.0, 2.25, 5.5, 4.4,
         [{"text": "•  " + ln, "size": 13, "color": BODY, "space_after": 14, "line_spacing": 1.15} for ln in future])
footer(s)

# ===========================================================================
# P18 总结 & Q&A
# ===========================================================================
s = new_slide(prs)
s.shapes.add_picture(WM_FAINT, Inches(8.1), Inches(1.55), Inches(4.9), Inches(4.9))
add_text(s, 0.65, 0.55, 8.0, 0.6, [{"text": "总结", "size": 26, "bold": True, "color": INK}])
rect(s, 0.67, 1.18, 0.72, 0.055, fill=PRIMARY, rounded=False)
recaps = [
    ("可运行", "三路检测 + 8 类审核 + 策略处置 + 证据化报告；一键 run.py 审核 unclassified 并出表", PRIMARY, "EEF2FF"),
    ("可解释", "每条结论附时间戳 + 描述 + 敏感词证据；同时输出 JSON 与 Excel 4 个工作表", PURPLE, "F5F3FF"),
    ("可迭代", "数据驱动配置、提示词线索、降级兜底与问题导向修复：从漏检到 hit 0.99，从 0 误报到稳定识别", GREEN, "F0FDF4"),
]
for i, (t, d, col, fill) in enumerate(recaps):
    cy = 1.55 + i * 1.42
    rect(s, 0.65, cy, 7.3, 1.24, fill=fill, line=BORDER, radius=0.08)
    add_text(s, 0.88, cy + 0.14, 1.4, 0.5, [{"text": t, "size": 18, "bold": True, "color": col}])
    add_text(s, 2.25, cy + 0.16, 5.5, 0.95, [{"text": d, "size": 12.5, "color": BODY, "line_spacing": 1.12}], anchor="middle")
add_text(s, 0.65, 5.85, 9.5, 0.7, [{"text": "谢谢聆听 · 敬请各位老师批评指正", "size": 24, "bold": True, "color": INK}])
add_text(s, 0.65, 6.6, 10.5, 0.36, [{"text": "项目地址：https://github.com/Benbi05/-molmo2-video-moderation", "size": 12.5, "bold": True, "color": PRIMARY}])
s.shapes.add_picture(LOGO, Inches(11.75), Inches(5.8), Inches(1.05), Inches(1.05))

OUT.parent.mkdir(parents=True, exist_ok=True)
try:
    prs.save(str(OUT))
    saved = OUT
except PermissionError:
    saved = OUT.with_name(OUT.stem + "_新版.pptx")
    prs.save(str(saved))
    print("原文件被占用，已另存为：", saved)
print("saved:", saved, "slides:", len(prs.slides))
