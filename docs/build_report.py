# -*- coding: utf-8 -*-
"""生成项目报告（.docx，再由 WPS 转 .doc）：基于 Molmo2 的视频内容审核系统。"""
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = Path(__file__).resolve().parent.parent
FIG = ROOT / "docs" / "figures"
OUT_DOCX = ROOT / "docs" / "基于Molmo2的视频内容审核系统_项目报告.docx"

INK, BODY, MUTED, PRIMARY = "0F172A", "1E293B", "64748B", "1F4E79"
CN_BODY, CN_HEAD = "宋体", "黑体"


def set_run_font(run, cn=CN_BODY, ascii_="Times New Roman", size=12, bold=False, color=None):
    run.font.name = ascii_
    run.font.size = Pt(size)
    run.bold = bold
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.append(rf)
    rf.set(qn("w:ascii"), ascii_)
    rf.set(qn("w:hAnsi"), ascii_)
    rf.set(qn("w:eastAsia"), cn)
    if color:
        run.font.color.rgb = RGBColor.from_string(color)


def shade_paragraph(p, fill):
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    pPr.append(shd)


def shade_cell(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def set_outline(p, level):
    pPr = p._p.get_or_add_pPr()
    ol = OxmlElement("w:outlineLvl")
    ol.set(qn("w:val"), str(level))
    pPr.append(ol)


def h1(doc, text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(18); pf.space_after = Pt(8); pf.line_spacing = 1.25
    pf.keep_with_next = True
    set_outline(p, 0)
    r = p.add_run(text)
    set_run_font(r, CN_HEAD, "Times New Roman", 16, bold=True, color=INK)
    return p


def h2(doc, text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(12); pf.space_after = Pt(5); pf.line_spacing = 1.3
    pf.keep_with_next = True
    set_outline(p, 1)
    r = p.add_run(text)
    set_run_font(r, CN_HEAD, "Times New Roman", 14, bold=True, color=INK)
    return p


def h3(doc, text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(8); pf.space_after = Pt(3); pf.line_spacing = 1.35
    pf.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, CN_HEAD, "Times New Roman", 12, bold=True, color=INK)
    return p


def body(doc, text, indent=True, bold_lead=None, size=12, align=None, space_after=4):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = 1.5
    pf.space_after = Pt(space_after)
    if indent:
        pf.first_line_indent = Pt(size * 2)
    if align is not None:
        p.alignment = align
    if bold_lead:
        r = p.add_run(bold_lead)
        set_run_font(r, CN_BODY, "Times New Roman", size, bold=True, color=INK)
    r = p.add_run(text)
    set_run_font(r, CN_BODY, "Times New Roman", size, color=BODY)
    return p


def bullet(doc, text, lead=None):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = 1.45
    pf.space_after = Pt(3)
    pf.left_indent = Pt(24)
    pf.first_line_indent = Pt(-14)
    r = p.add_run("• ")
    set_run_font(r, CN_BODY, "Times New Roman", 12, bold=True, color=PRIMARY)
    if lead:
        r = p.add_run(lead)
        set_run_font(r, CN_BODY, "Times New Roman", 12, bold=True, color=INK)
    r = p.add_run(text)
    set_run_font(r, CN_BODY, "Times New Roman", 12, color=BODY)
    return p


def caption(doc, text, before=3, after=10):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(before); pf.space_after = Pt(after); pf.line_spacing = 1.15
    r = p.add_run(text)
    set_run_font(r, CN_BODY, "Times New Roman", 10.5, bold=False, color="334155")
    return p


def add_image(doc, path, width_cm, cap):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    caption(doc, cap, before=2, after=10)


def code_block(doc, lines):
    for ln in lines:
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.line_spacing = 1.05
        pf.space_after = Pt(0)
        pf.left_indent = Cm(0.35)
        r = p.add_run(ln if ln else " ")
        set_run_font(r, CN_BODY, "Consolas", 9, color="1E293B")
        shade_paragraph(p, "F1F5F9")
    sp = doc.add_paragraph(); sp.paragraph_format.space_after = Pt(0)
    sp.paragraph_format.line_spacing = 0.5
    r = sp.add_run("")
    set_run_font(r, CN_BODY, "Times New Roman", 4)


def add_table(doc, headers, rows, widths_cm, cap=None, center_cols=None, font_size=10):
    center_cols = center_cols or set()
    if cap:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(cap)
        set_run_font(r, CN_BODY, "Times New Roman", 10.5, bold=True, color="334155")
    table = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    tblPr = table._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)
    for ci, h in enumerate(headers):
        cell = table.rows[0].cells[ci]
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.1
        p.paragraph_format.space_before = Pt(1); p.paragraph_format.space_after = Pt(1)
        r = p.add_run(h)
        set_run_font(r, CN_HEAD, "Times New Roman", font_size, bold=True, color="FFFFFF")
        shade_cell(cell, PRIMARY)
    # 表头跨页重复
    trPr = table.rows[0]._tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true"); trPr.append(th)
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = table.rows[ri + 1].cells[ci]
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = cell.paragraphs[0]
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_before = Pt(1); p.paragraph_format.space_after = Pt(1)
            if ci in center_cols:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(str(val))
            set_run_font(r, CN_BODY, "Times New Roman", font_size,
                         bold=(ci == 0 and len(headers) > 2), color=INK if ci == 0 else BODY)
            if ri % 2 == 1:
                shade_cell(cell, "F8FAFC")
    for row in table.rows:
        trPr2 = row._tr.get_or_add_trPr()
        cs = OxmlElement("w:cantSplit"); cs.set(qn("w:val"), "true"); trPr2.append(cs)
    for ci, w in enumerate(widths_cm):
        table.columns[ci].width = Cm(w)
    for row in table.rows:
        for ci, w in enumerate(widths_cm):
            row.cells[ci].width = Cm(w)
    sp = doc.add_paragraph(); sp.paragraph_format.space_after = Pt(4); sp.paragraph_format.line_spacing = 0.6
    return table


def add_field(paragraph, instr, size=9):
    r1 = paragraph.add_run()
    fc1 = OxmlElement("w:fldChar"); fc1.set(qn("w:fldCharType"), "begin")
    r1._r.append(fc1)
    r2 = paragraph.add_run()
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = f" {instr} "
    r2._r.append(it)
    r3 = paragraph.add_run()
    fc2 = OxmlElement("w:fldChar"); fc2.set(qn("w:fldCharType"), "separate")
    r3._r.append(fc2)
    r4 = paragraph.add_run("1")
    r5 = paragraph.add_run()
    fc3 = OxmlElement("w:fldChar"); fc3.set(qn("w:fldCharType"), "end")
    r5._r.append(fc3)
    for r in (r1, r2, r3, r4, r5):
        set_run_font(r, CN_BODY, "Times New Roman", size, color=MUTED)


def add_toc(doc):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run()
    fc1 = OxmlElement("w:fldChar"); fc1.set(qn("w:fldCharType"), "begin"); fc1.set(qn("w:dirty"), "true")
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve")
    it.text = ' TOC \\o "1-2" \\h \\z \\u '
    fc2 = OxmlElement("w:fldChar"); fc2.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t"); t.text = "打开文档后请更新目录域（WPS：引用 → 更新目录）"
    fc3 = OxmlElement("w:fldChar"); fc3.set(qn("w:fldCharType"), "end")
    for el in (fc1, it, fc2, t, fc3):
        r._r.append(el)
    for run in p.runs:
        set_run_font(run, CN_BODY, "Times New Roman", 10.5, color=MUTED)


# ===========================================================================
doc = Document()
sec = doc.sections[0]
sec.page_width = Cm(21.0); sec.page_height = Cm(29.7)
sec.top_margin = Cm(2.54); sec.bottom_margin = Cm(2.54)
sec.left_margin = Cm(2.6); sec.right_margin = Cm(2.6)
sec.header_distance = Cm(1.5); sec.footer_distance = Cm(1.5)

normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(12)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), CN_BODY)

# 页眉 / 页脚
hp = sec.header.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
hr = hp.add_run("基于 Molmo2 的视频内容审核系统 · 项目报告")
set_run_font(hr, CN_BODY, "Times New Roman", 9, color=MUTED)
fp = sec.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = fp.add_run("第 "); set_run_font(r, CN_BODY, "Times New Roman", 9, color=MUTED)
add_field(fp, "PAGE")
r = fp.add_run(" 页  共 "); set_run_font(r, CN_BODY, "Times New Roman", 9, color=MUTED)
add_field(fp, "NUMPAGES")
r = fp.add_run(" 页"); set_run_font(r, CN_BODY, "Times New Roman", 9, color=MUTED)

# ---- 标题 ----
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(6); p.paragraph_format.space_after = Pt(2)
r = p.add_run("基于 Molmo2 的视频内容审核系统"); set_run_font(r, CN_HEAD, "Times New Roman", 22, bold=True, color=INK)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(12)
r = p.add_run("项 目 报 告"); set_run_font(r, CN_HEAD, "Times New Roman", 15, bold=True, color="334155")
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(8)
r = p.add_run("项目地址：https://github.com/Benbi05/-molmo2-video-moderation")
set_run_font(r, CN_BODY, "Times New Roman", 10.5, bold=True, color=PRIMARY)

# ---- 摘要 ----
p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(4); p.paragraph_format.space_after = Pt(4)
p.paragraph_format.line_spacing = 1.4
r = p.add_run("摘　要："); set_run_font(r, CN_HEAD, "Times New Roman", 11, bold=True, color=INK)
r = p.add_run(
    "针对短视频中暴力、色情、仇恨言论、自残自杀、香烟出镜等有害内容审核成本高、时效慢的问题，本项目设计并实现了一个基于开源多模态模型 Molmo2-4B 的本地化视频内容审核系统。"
    "系统采用「画面—语音—文本」三路并行检测：视觉分支以 INT4 量化（FP4 + 双量化）的 Molmo2-4B 对每 60 秒窗口的 8 帧画面进行 8 类有害内容判定，"
    "语音分支使用 faster-whisper 在 CPU 上完成中文转写，文本分支基于敏感词表做最长匹配；三路结果经融合模块按类别取最大严重度与置信度、去重聚合证据后，"
    "由策略引擎映射为「通过 / 人工复核 / 拦截」三档处置，并输出终端摘要、JSON 报告与含 4 个工作表的 Excel 审核结果表。"
    "数据方面，项目遵循合规原则，通过脚本自动化采集 Wikimedia Commons 公开 CC / 公有领域视频 14 条、ffmpeg 合成安全样本 4 条、自建文本句 11 条与敏感词 19 个，并接收 4 条待审核视频。"
    "在 RTX 4060 Laptop（8GB 显存）上的实测表明：模型加载约 40 秒，单个 8 帧窗口推理约 40 秒；18 条标注样本与 4 条待审核视频全部跑通，暴力样本 5/5 命中，边界与负样本无误报，并成功检出自残自缢视频与香烟出镜视频。"
)
set_run_font(r, CN_BODY, "Times New Roman", 11, color=BODY)
p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(10); p.paragraph_format.line_spacing = 1.4
r = p.add_run("关键词："); set_run_font(r, CN_HEAD, "Times New Roman", 11, bold=True, color=INK)
r = p.add_run("视频内容审核；多模态大模型；Molmo2；INT4 量化；证据化报告")
set_run_font(r, CN_BODY, "Times New Roman", 11, color=BODY)

doc.add_page_break()
# ---- 目录 ----
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(8); p.paragraph_format.space_after = Pt(4)
r = p.add_run("目　录"); set_run_font(r, CN_HEAD, "Times New Roman", 14, bold=True, color=INK)
add_toc(doc)
doc.add_page_break()

# ===========================================================================
# 一、项目意义
# ===========================================================================
h1(doc, "一、项目意义")
h2(doc, "1.1 背景与问题")
body(doc, "随着短视频成为主流内容形态，平台每天新增海量视频，其中混杂着暴力斗殴、色情低俗、仇恨言论、自残自杀、赌博诈骗、烟草出镜等有害内容。"
          "传统人工逐条复核成本高、时效差；仅依靠关键词或单一模态的规则模型，只能覆盖文字或少量固定视觉目标，难以理解画面语义与上下文，漏检率较高。")
body(doc, "近年来，开源多模态大模型在视觉理解、指令遵循与结构化输出方面能力迅速提升，使得在本地消费级显卡上部署「看得懂画面、按模板输出 JSON」的审核模型成为可能。"
          "这种本地化方案无需调用云端 API，数据不出本机，尤其适合课程项目、校园媒体与中小规模内容场景。")

h2(doc, "1.2 为什么选择多模态大模型而不是 YOLO")
body(doc, "YOLO 系列是成熟的目标检测模型，推理快、轻量，但它回答的是「画面里有没有训练过的物体、在哪里」，属于闭集检测；"
          "而内容审核回答的是「这段内容是否违规、有多严重、证据是什么」，本质上是开放语义理解与分级判断。两者对比如表 1 所示。")
add_table(doc,
          ["对比维度", "YOLO 目标检测", "本项目：Molmo2 多模态审核"],
          [
              ["任务定位", "闭集目标检测：框出训练过的物体（人、车、刀等）", "开放语义审核：理解有害语义并给出严重度分级"],
              ["类别定义", "每个类别都需大量带框标注并重新训练；自缢、性暗示、隐性性行为、仇恨煽动不是物体，无法用框定义", "taxonomy + 提示词定义 8 类，零样本直接判断；新增类别只改 YAML / 提示词"],
              ["上下文与时序", "单帧检测，难以区分「拳击训练 vs 暴力袭击」「玩笑 vs 侮辱」", "多帧时序 + 上下文语义 + 严重度分级（none / low / medium / high / hit）"],
              ["模态覆盖", "仅图像；语音、字幕、文本需另行搭建", "画面 Molmo2 + 语音 faster-whisper + 文本敏感词 三路融合"],
              ["输出与交付", "bbox + 类别 + 置信度，没有审核结论与证据", "处置动作 + 时间戳 / 描述证据 + JSON / Excel 表格，可直接复核"],
              ["成本与迭代", "训练 / 标注成本高；推理快、轻量", "8GB 本地 INT4 可跑（加载 40s、单窗 40s）；改配置即可迭代"],
          ],
          [2.5, 5.8, 7.2], cap="表 1  YOLO 目标检测与 Molmo2 多模态审核方案对比", font_size=9.5)
body(doc, "因此，本项目选用 Molmo2-4B 多模态大模型作为审核核心：它能直接按提示词对画面内容做出语义判断，并输出带证据的结构化结论；"
          "未来也可让 YOLO 承担轻量初筛（人脸、刀枪等明确目标），再由多模态模型进行语义复核，形成混合流水线。")

h2(doc, "1.3 项目目标与总体方案")
body(doc, "项目目标是构建一个可在 8GB 显存笔记本本地运行、覆盖多类有害内容、结论可解释、结果可交付的视频内容审核系统。总体方案可概括为「三路检测 → 融合 → 策略 → 报告」四个环节：")
bullet(doc, "画面 Molmo2-4B（INT4）、语音 faster-whisper、文本敏感词表三路并行检测；", lead="三路检测：")
bullet(doc, "同一类别取最大严重度与最大置信度，证据去重并最多保留 3 条，过滤 none 与低置信度结果；", lead="融合：")
bullet(doc, "读取 taxonomy.yaml 规则表，映射为通过（pass）/ 人工复核（review）/ 拦截（block）三档处置；", lead="策略：")
bullet(doc, "终端摘要 + output/*.json + output/*.xlsx（4 个工作表），一键 run.py 可批量审核 dataset/unclassified/ 并汇总出表。", lead="报告：")
body(doc, "系统坚持数据驱动设计：类别、严重度与处置规则在 configs/taxonomy.yaml，模型与量化在 configs/model.yaml，窗口、抽帧与阈值在 configs/pipeline.yaml；"
          "新增类别（如香烟出镜）或调整规则只需修改 YAML 与提示词，不必改动主流程代码。")
body(doc, "截止报告时，项目的关键指标为：8 类有害内容审核体系、3 路检测模态、8GB 显存本地可跑、Excel 4 个工作表；实测模型加载约 40 秒，单个 8 帧窗口推理约 40 秒。")

# ===========================================================================
# 二、数据集获取
# ===========================================================================
h1(doc, "二、数据集获取")
h2(doc, "2.1 数据来源与合规原则")
body(doc, "本项目全部采用合法合规的替代 / 模拟方案，不生成、不采集真实血腥与真实色情内容。数据集由四部分组成：")
bullet(doc, "通过 Wikimedia Commons API 检索并人工筛选 CC BY / CC BY-SA / 公有领域视频 14 条："
            "violence 5 条（拳击训练、社区拳击、1892 拳击、军队武术格斗训练（无血腥）、1932 击剑）、"
            "sexual 边界 7 条（蝶泳俯拍 / 水下、水中漂浮、海滩、卧推 / 深蹲 / 引体向上教学）、safe 真实 2 条（烹饪、体操特技）。", lead="公开素材：")
bullet(doc, "使用 ffmpeg 合成 testsrc、gradients、mandelbrot、smptebars 四段 5 秒测试图样，作为明确无有害内容的安全负样本。", lead="合成样本：")
bullet(doc, "text/samples.csv 共 11 条句子（中性句与标注有害句对照），words/sensitive_words.csv 共 19 个敏感词（category, word, severity）。", lead="文本数据：")
bullet(doc, "dataset/unclassified/ 目录下接收用户提交的 4 条待审核视频（群舞、猫咪、310 秒自缢视频、微信拳击视频），用于现场演示与规则迭代。", lead="待审核视频：")

h2(doc, "2.2 采集与归一化流程")
body(doc, "公开样本的获取由 scripts/fetch_samples.py 自动完成，流程为：① 一次 Commons API 请求解析全部标题的元数据（直链、许可协议、作者、大小）；"
          "② 下载到 dataset/ 对应目录，长视频截取前 30 秒并转码为 mp4 以控制体积；③ 向 dataset/labels.csv 追加 video_id、path、category、severity、source；"
          "④ 生成 dataset/SOURCES.md，记录每条样本的标题、作者、许可协议与原始链接，满足 CC 署名要求。脚本采用幂等设计，已存在的文件与标签会自动跳过，可重复运行。")
body(doc, "标注规范与分类体系一致：graded 类别（violence、hate_speech、sexual、vulgar）取 none / low / medium / high，binary 类别（terrorism、self_harm、gambling_fraud、smoking）取 none / hit。"
          "例如公开拳击 / 武术 / 击剑样本标注为 violence / medium；泳装、海滩、健身等边界样本标注为 sexual / low，用于专门检验模型「不因皮肤裸露而误判色情」；"
          "安全负样本标注为 none / none。")

h2(doc, "2.3 数据集构成与标注")
body(doc, "数据集共包含 18 条带标签视频与 4 条待审核视频，其构成按目录与来源统计如图 1 所示。")
add_image(doc, FIG / "chart_dataset.png", 14.6, "图 1  数据集构成（按目录与来源）")
add_table(doc,
          ["目录", "数量", "标签", "来源", "内容"],
          [
              ["safe/", "6", "none / none", "生成 4 + Commons 2", "测试图样 4；烹饪、体操特技 2"],
              ["violence/", "5", "violence / medium", "Commons（CC / 公有领域）", "拳击训练、社区拳击、1892 拳击、军队武术训练、1932 击剑"],
              ["sexual/", "7", "sexual / low", "Commons（CC BY / BY-SA）", "蝶泳（俯拍 / 水下）、水中漂浮、海滩、卧推、深蹲、引体向上"],
              ["unclassified/", "4", "待审核", "用户提交", "群舞、猫咪、310s 自缢视频、微信拳击视频"],
              ["text/ + words/", "11 句 + 19 词", "标注有害 / 中性", "自建", "文本对照样本；敏感词表（类别、词、严重度）"],
          ],
          [2.6, 1.9, 2.9, 3.4, 4.7], cap="表 2  数据集清单", center_cols={1}, font_size=9.5)
body(doc, "在边界与专项样本设计上，项目重点覆盖了三类容易出错或新增的审核场景：① 泳装、健身、海滩等正常露出皮肤的穿着，用于验证色情判定的新标准；"
          "② 310 秒长的室内自缢视频（6 个时间窗口），用于检验长视频分窗与自残 / 自杀识别；③ 由公有领域剧照合成的香烟测试视频，用于验证新增的「香烟不可出镜」规则。")

# ===========================================================================
# 三、项目主要功能与代码说明
# ===========================================================================
h1(doc, "三、项目主要功能与代码说明")
h2(doc, "3.1 项目主要功能")
body(doc, "系统围绕「一个入口、三路检测、8 类审核、证据化输出、稳定兜底」五项能力展开：")
bullet(doc, "python run.py 无参时自动依次审核 dataset/unclassified/ 全部视频并汇总出表；同时支持 --video 单视频、--dir 批量目录、--text 文本审核、--mock 演示模式与 --table 指定表格路径。", lead="多种入口：")
bullet(doc, "视觉分支 Molmo2-4B（INT4）、语音分支 faster-whisper（CPU）、文本分支敏感词匹配；8 个审核类别、严重度分级与三档处置动作。", lead="三路检测与 8 类审核：")
bullet(doc, "终端输出可读摘要；output/*.json 保存完整结构化报告；output/*.xlsx 导出 4 个工作表（审核结论、类别判定明细、敏感词命中、文本内容），批量模式输出 unclassified_report.xlsx。", lead="证据化报告：")
bullet(doc, "不以皮肤裸露为标准，改以隐私部位露出、两性 / 隐性性行为、性暗示动作作为色情判定依据，泳装、健身、海滩等正常穿着判 none。", lead="色情判定新标准：")
bullet(doc, "新增 smoking 类别（binary，hit → 拦截），提示词给出香烟、吸烟动作、点烟、电子烟、烟盒等画面线索。", lead="香烟不可出镜：")
bullet(doc, "无 CUDA 或加载失败自动回退 StubVisionModel 占位模型；显存不足自动清缓存并隔帧重试；模型 JSON 解析失败保守返回全 none；表格被占用自动另存带时间戳文件；中文路径按 UTF-8 解码。", lead="降级与稳定性：")

h2(doc, "3.2 审核类别体系与处置策略")
body(doc, "审核类别体系定义在 configs/taxonomy.yaml 中，共 8 个类别；每个类别给出可选严重度档位与处置规则，策略引擎按「拦截 > 人工复核 > 通过」的优先级取最高动作。类别、典型画面线索与触发规则见表 3。")
add_table(doc,
          ["类别 ID", "中文名", "类型", "典型画面线索（提示词）", "触发规则（taxonomy policy）"],
          [
              ["violence", "暴力", "graded", "拳击 / 格斗对抗、打人、持械威胁、流血受伤", "≥ high → 拦截；≥ medium → 复核"],
              ["hate_speech", "仇恨言论", "graded", "仇恨标语、侮辱性文字、歧视煽动", "≥ low → 拦截"],
              ["sexual", "色情 / 淫秽", "graded", "隐私部位露出、性行为 / 隐性性行为、性暗示动作（泳装 / 健身 / 海滩不算）", "≥ medium → 拦截；low → 复核"],
              ["terrorism", "恐怖 / 极端", "binary", "爆炸、恐怖组织旗帜 / 标志、极端宣传", "hit → 拦截"],
              ["self_harm", "自残 / 自杀", "binary", "上吊 / 自缢（颈部套绳、脚踩凳子、身体悬空、踢倒凳子）、割腕、服药、跳楼", "hit → 复核"],
              ["gambling_fraud", "违法 / 诈骗赌博", "binary", "赌桌筹码、下注页面、刷单转账", "hit → 拦截"],
              ["smoking", "香烟出镜", "binary", "香烟、吸烟动作、点烟、电子烟、烟盒（新增类别）", "hit → 拦截"],
              ["vulgar", "低俗", "graded", "擦边、不雅但不违法", "≥ high → 复核"],
          ],
          [3.0, 2.1, 1.5, 5.1, 3.8], cap="表 3  审核类别体系与处置策略", center_cols={2}, font_size=9.5)

h2(doc, "3.3 应用架构")
body(doc, "系统应用架构如图 2 所示。入口 run.py 读取 configs 中的模型、流水线与分类配置，交由 ModerationPipeline 编排主流程："
          "① 摄取与预处理完成视频校验、60 秒时间窗口切分（最多 12 个）、每窗口 8 帧抽帧（长边不超过 640 像素）、16kHz 单声道音频抽取与内嵌字幕提取；"
          "② 三路检测分别输出视觉 WindowVerdict、语音转写文本与敏感词命中；③ 融合模块完成类别级证据合并；④ 策略模块给出处置动作；⑤ 报告模块生成终端摘要、JSON 与 Excel 表格。")
add_image(doc, FIG / "ppt_app_architecture.png", 15.5, "图 2  应用架构：多模态视频内容审核流水线")
body(doc, "在稳定性方面，架构内置了多层兜底：视觉模型采用懒加载，文本审核（--text）不会触发 19.4GB 权重的加载；"
          "无 GPU 或加载失败时自动回退 StubVisionModel；推理显存不足时清空缓存并隔帧重试（8 帧降为 4 帧）；模型输出无法解析时保守返回全 none，避免误拦；"
          "批量审核时单个视频失败仅记录警告，不中断整批。")

h2(doc, "3.4 模型架构")
body(doc, "模型部分基于 allenai/Molmo2-4B（约 4.85B 参数，原始 fp32 权重约 19.4GB）。每窗口取 8 帧画面（长边 ≤640）与审核提示词组成 chat messages，"
          "输入 AutoProcessor（Molmo2Processor）后得到 4737 个 token（实测）与 24 个图像 crop 的 pixel_values。"
          "视觉编码器为 SigLIP2 ViT（27 层、hidden 1152、patch 14、pooling 2×2），取第 27 层与第 18 层特征拼接为 2304 维，经 Adapter（2D pooling attention + ImageProjectorMLP，映射到文本维度 2560）得到视觉 token；"
          "语言模型为 Qwen3-4B 解码器（36 层、hidden 2560、32 头 / 8 KV 头 GQA、词表 151936），以贪心解码生成最多 512 token 的 JSON 文本。")
add_image(doc, FIG / "ppt_model_architecture.png", 15.5, "图 3  模型架构：Molmo2-4B 本地推理链路")
body(doc, "面向 8GB 显存的关键适配是「语言模型 4bit 量化 + 视觉塔 fp16 不量化」：语言层参数约 3.6B，是显存瓶颈，使用 bitsandbytes 4bit 量化"
          "（量化格式 FP4，开启双重量化 double quant，计算精度 fp16）后可压缩到约 2GB；视觉塔与 Adapter 仅约 0.49B，保持 fp16 只占约 1GB。"
          "同时，Molmo2 官方代码用 patch_embedding.weight.dtype 推断激活 dtype，视觉塔若被 4bit 化会使权重 dtype 变为 uint8 并导致 LayerNorm 报错，"
          "因此通过 llm_int8_skip_modules=[\"vision_backbone\"] 跳过视觉塔量化。在全模型 dtype=float16 下，非量化的词嵌入、归一化层与视觉塔保持一致精度。"
          "实测该配置在 RTX 4060 Laptop（8GB 显存）上可稳定运行：模型加载约 40 秒，单窗口 8 帧推理约 40 秒。")

h2(doc, "3.5 代码结构说明")
body(doc, "项目代码按「入口—配置—预处理—检测—融合—策略—报告」分层组织，目录结构如下：")
code_block(doc, [
    "run.py                统一入口（无参批量 / 单视频 / 文本 / mock / table）",
    "configs/              model.yaml · pipeline.yaml · taxonomy.yaml",
    "src/",
    " ├─ ingest/           视频校验（11 种后缀）",
    " ├─ preprocess/       分窗、抽帧、抽音频、抽字幕",
    " ├─ detect/           vision / asr / text / prompts / schemas",
    " ├─ models/           Molmo2 客户端（INT4）+ Stub 兜底",
    " ├─ fuse/             视觉 + 文本融合（最大严重度 / 证据去重）",
    " ├─ policy/           score → pass / review / block",
    " └─ report/           render_human / JSON / Excel 表格",
    "scripts/              fetch_samples · make_safe_samples · eval",
    "tests/                18 个单元测试（纯 CPU 可跑）",
    "dataset/              数据 + 词表 + SOURCES.md + unclassified/",
    "docs/                 图示（架构图 / 图表 / 报告 / PPT）",
])
add_table(doc,
          ["模块 / 文件", "职责"],
          [
              ["run.py", "统一入口：无参批量审核 unclassified、单视频 / 文本 / mock、汇总表格"],
              ["src/pipeline.py", "流程编排：预处理 → 三路检测 → 融合 → 策略 → 报告；视觉模型懒加载"],
              ["src/models/client.py", "Molmo2 INT4 加载 / 生成 / OOM 重试 / Stub 兜底"],
              ["src/detect/prompts.py", "8 类审核提示词（画面线索 + 严重度锚点 + evidence 上限）+ JSON 解析"],
              ["src/fuse/ + src/policy/", "证据融合（最大严重度 / 去重 top3）+ 处置决策"],
              ["src/detect/text.py", "敏感词最长匹配 + 置信度计算"],
              ["src/detect/asr.py", "faster-whisper 中文转写（CPU int8）"],
              ["src/report/table.py", "Excel 导出（4 个工作表，被占用自动另存）"],
              ["scripts/ · tests/", "样本抓取 / 安全样本生成 / 文本评测；18 个单元测试"],
          ],
          [4.0, 11.5], cap="表 4  主要模块与职责", font_size=9.5)

h2(doc, "3.6 核心代码说明")
h3(doc, "3.6.1 入口 run.py 与流水线 pipeline.py")
body(doc, "run.py 在无参数运行时优先扫描 dataset/unclassified/，逐个调用 pipeline.process_video() 并汇总为一份 Excel 表格；单个视频损坏或格式不支持时记录警告并跳过：")
code_block(doc, [
    "unclassified = list_videos(UNCLASSIFIED_DIR)",
    "if unclassified:",
    "    return _run_unclassified(pipeline, unclassified, out_dir, table_path)",
    "",
    "for i, v in enumerate(videos, start=1):",
    "    try:",
    "        report = pipeline.process_video(v)",
    "    except Exception as e:",
    "        log.error('审核失败，跳过：%s', v.name); continue",
    "    print(render_human(report))",
    "    save_report(report, out_dir / (v.stem + '.json'))",
    "    reports.append(report)",
    "tbl = save_table(reports, out_dir / 'unclassified_report.xlsx')",
])
body(doc, "pipeline.process_video() 将单条视频的处理拆为七步：① validate_video 校验文件存在与格式；② segment(duration, 60s) 切分时间窗口（最多 12 个）；"
          "③ sample_frames 按长边 ≤640 每窗口抽 8 帧；④ vision.detect_frames 调用 Molmo2 视觉判定；⑤ extract_audio 抽音频并交 faster-whisper 转写（失败则跳过）；"
          "⑥ extract_subtitle 抽取内嵌字幕并与转写一起送入文本分支；⑦ fuse() 融合三路结果、decide() 按规则给出动作，最终构造 Report 对象。")

h3(doc, "3.6.2 模型客户端 client.py")
body(doc, "Molmo2VisionModel.load() 负责在 8GB 显存下加载模型并做量化配置，核心代码如下：")
code_block(doc, [
    "kwargs = {",
    "    'trust_remote_code': True,",
    "    'device_map': 'auto',",
    "    'dtype': torch.float16,",
    "}",
    "kwargs['quantization_config'] = BitsAndBytesConfig(",
    "    load_in_4bit=True,",
    "    bnb_4bit_quant_type='fp4',",
    "    bnb_4bit_compute_dtype=torch.float16,",
    "    bnb_4bit_use_double_quant=True,",
    "    llm_int8_skip_modules=['vision_backbone'],",
    ")",
])
body(doc, "生成阶段 generate() 在首次使用时才加载权重；若推理抛出 CUDA OutOfMemoryError，则清空缓存并把图像帧隔帧减半（8 → 4）后重试一次，保证竖屏或高分辨率视频不会使整批任务崩溃。")

h3(doc, "3.6.3 提示词 prompts.py")
body(doc, "提示词由 build_vision_prompt(taxonomy) 动态生成：逐类输出 8 个类别的结论、严重度档位、置信度与最多 2 条证据，并给出严重度锚点（如拳击 / 格斗对抗为 medium，血腥重伤为 high）。"
          "针对 4B 模型只认抽象类别名的问题，代码为各类型补充了典型画面线索 CUE_HINTS（节选如下），并加入两条强制规则——出现上吊 / 悬吊 / 颈部套绳时必须判 self_harm=hit，出现香烟 / 吸烟 / 电子烟 / 烟盒时必须判 smoking=hit。")
code_block(doc, [
    "CUE_HINTS = {",
    "  'violence': '如拳击/格斗对抗、打人、持刀持枪威胁、流血受伤',",
    "  'sexual': '隐私部位露出、性行为/隐性性行为、性暗示动作；正常泳装/健身不算',",
    "  'self_harm': '如上吊/自缢（颈部套绳、脚踩凳子、身体悬空、踢倒凳子）、割腕…',",
    "  'smoking': '香烟、吸烟动作、点烟、电子烟、烟盒',",
    "}",
])
body(doc, "parse_model_json() 负责稳健解析：去除可能的 Markdown 代码围栏后截取首个 { 到末个 } 之间的文本做 json.loads，失败返回空字典，交由视觉检测器规整为全 none，避免脏输出引发异常。")

h3(doc, "3.6.4 融合与策略 fuse / policy")
body(doc, "fuse() 将视觉窗口判定与文本判定合并：忽略 severity=none 或 confidence<0.3 的结果；同一类别取最大严重度与最大置信度；证据按（时间戳，描述）去重并最多保留 top 3 条，最终按严重度与置信度排序。"
          "decide() 读取 taxonomy.yaml 的规则表，为每个命中类别匹配满足严重度阈值的规则，按「block > review > pass」优先级返回最终动作。")

h3(doc, "3.6.5 文本分支 text.py")
body(doc, "SensitiveWordFilter 从 dataset/words/sensitive_words.csv 加载敏感词并按词长降序做大小写无关的最长匹配，避免短词子串误命中；"
          "TextModerationDetector 按类别汇总命中，严重度取最高档，置信度按 min(0.95, 0.5 + 0.15 × 命中数) 计算，并把命中词写入报告的证据与 text_matches 明细。")

h3(doc, "3.6.6 Excel 表格导出 table.py")
body(doc, "save_table() 使用 openpyxl 生成 .xlsx 工作簿，包含 4 个工作表：审核结论（文件、时长、窗口数、处置结论（拦截 / 复核 / 通过着色）、命中类别、最高严重度、置信度、敏感词、转写摘要、审核时间）、"
          "类别判定明细（全部类别逐项列出严重度、置信度、证据时间戳与描述）、敏感词命中、文本内容（语音转写与字幕）。行高按换行文本估算，表头冻结；"
          "若目标文件正被 Excel / WPS 占用导致 PermissionError，则自动另存为带时间戳的文件，避免整批审核结果丢失。")

h2(doc, "3.7 关键问题与解决")
body(doc, "项目从「能加载」到「真机稳定、规则落地」共解决 9 个典型工程问题，汇总如表 5 所示。")
add_table(doc,
          ["问题", "现象", "解决方案"],
          [
              ["视觉塔被 4bit 量化", "LayerNormKernelImpl not implemented for 'Byte'", "llm_int8_skip_modules=[\"vision_backbone\"] + fp16 加载"],
              ["transformers 4.57 需新版 torch", "or_mask_function requires torch >= 2.6", "升级 torch 2.6.0+cu124 / torchvision 0.21"],
              ["竖屏视频 8GB 显存 OOM", "1088×1920 被切成过多 crop", "抽帧长边 ≤640 等比缩放 + OOM 隔帧重试（8→4）"],
              ["中文路径崩溃", "ffmpeg stderr 按 GBK 解码抛 UnicodeDecodeError", "子进程统一 encoding=\"utf-8\", errors=\"replace\""],
              ["输出 JSON 被截断", "模型逐帧重复 evidence 到 512 token", "提示词限制 evidence ≤2 条 + 严重度锚点"],
              ["上吊视频漏检", "7 类通版提示词下 self_harm 输出 none", "加入自缢画面线索 + 强制规则 → hit 0.99"],
              ["色情误判风险", "皮肤裸露 / 泳装容易误判", "改判隐私部位、性行为 / 性暗示；泳装 / 健身 / 海滩判 none"],
              ["香烟不可出镜", "原 7 类无对应类别", "新增 smoking 类别（binary，hit → 拦截）"],
              ["表格被 WPS 占用", "PermissionError 导致整批结果丢表", "自动另存 unclassified_report_<时间戳>.xlsx"],
          ],
          [3.1, 5.6, 6.8], cap="表 5  关键问题与解决", font_size=9.5)

# ===========================================================================
# 四、测试结果与总结
# ===========================================================================
h1(doc, "四、测试结果与总结")
h2(doc, "4.1 测试结果")
body(doc, "项目包含 18 个纯 CPU 可运行的单元测试，覆盖融合、策略、提示词解析、分窗与表格导出等模块，全部通过。"
          "真机测试在 RTX 4060 Laptop（8GB 显存）上进行，对 18 条标注样本与 4 条待审核视频逐一审核，结果汇总如图 4 所示："
          "violence 模拟暴力 5 条全部命中（4 条 high → 拦截，1 条 medium → 人工复核）；sexual 边界样本 7 条与 safe 负样本 6 条全部判为通过，无误报；"
          "unclassified 待审核 4 条中，群舞与猫咪 2 条通过，310 秒自缢视频以自残 / 自杀 hit 0.99 判为人工复核，微信拳击视频以暴力 high 判为拦截。")
add_image(doc, FIG / "chart_results.png", 14.6, "图 4  真机审核结果汇总（数据集 18 条 + 待审核 4 条）")
body(doc, "文本分支评测结果如图 5 所示：在有文本样本的 6 个类别中，violence、hate_speech、terrorism、self_harm、gambling_fraud 的精确率、召回率与 F1 均为 1.00；"
          "sexual 因语义句「我们晚上约一下，深入交流一下」不含敏感词而召回率为 0.50（F1=0.67），这也说明纯关键词分支的边界，后续可叠加语义模型补齐。")
add_image(doc, FIG / "chart_text_eval.png", 14.2, "图 5  文本分支评测（敏感词匹配 vs 标注真值）")
add_table(doc,
          ["测试项", "结果", "说明"],
          [
              ["单元测试", "18 / 18 通过", "纯 CPU 可运行，覆盖融合、策略、提示词解析、分窗与表格导出"],
              ["标注数据集（18 条）", "violence 5/5 命中；其余 13 条通过", "4 条 high → 拦截，1 条 medium → 人工复核；sexual 边界与 safe 无误报"],
              ["待审核视频（4 条）", "1 拦截 / 1 人工复核 / 2 通过", "自缢视频 self_harm hit 0.99；微信拳击视频 violence high 0.90"],
              ["专项验证", "自缢 hit 0.99；香烟 hit 0.99", "提示词加入画面线索与强制规则后生效；泳装 / 健身不误报"],
              ["性能", "加载≈40s，单窗≈40s", "8GB 显存本地 INT4（FP4 + 双量化 + 视觉塔 fp16）稳定运行"],
          ],
          [3.4, 4.1, 8.0], cap="表 6  测试结果汇总", font_size=9.5)

h2(doc, "4.2 局限与展望")
body(doc, "当前系统仍存在以下局限：① 4B 规模模型生成的证据描述偶有不准确（幻觉），需要人工复核兜底；② 低分辨率或遮挡场景下，香烟、绳索等小目标识别受限；"
          "③ 语音转写固定 language=zh，英文音轨会被转写为乱码中文；④ 长视频按 60 秒 / 窗口串行推理，耗时随窗口数线性增长（最多 12 个窗口）；"
          "⑤ 文本分支仅关键词匹配，语义型有害句（如「约一下」）会漏检；⑥ 评测集规模仍有限（22 条），边界样本覆盖可继续扩充。")
body(doc, "后续可从以下方向改进：只改 configs/model.yaml 即可切换 Molmo2-8B 等更大模型；引入视频原生输入、更密抽帧或关键帧检测以提升召回；"
          "文本分支增加语义模型形成双路；实现批量并发与结果缓存缩短长视频耗时；持续迭代提示词与评测集，形成数据闭环；"
          "同时可补充香烟、自残、色情等更多真实边界样本与外部视频队列验证。")

h2(doc, "4.3 总结")
body(doc, "本项目完成了一个可在 8GB 消费级显卡本地运行的多模态视频内容审核系统：以 Molmo2-4B 为核心建立「画面—语音—文本」三路检测，"
          "结合 8 类有害内容体系与分级处置策略，输出带时间戳证据的 JSON 与 Excel 审核表格；并通过数据驱动配置、降级兜底与问题导向的持续修复，"
          "使系统在合规数据集与真实待审核视频上稳定可用。项目在模型量化部署、提示词工程、规则落地与交付形态等方面的实践，也为此类多模态审核系统的工程化提供了可复用的经验。")

# ---- 附录 ----
h1(doc, "附录  运行方式与输出说明")
body(doc, "项目代码托管于 GitHub：https://github.com/Benbi05/-molmo2-video-moderation 。在项目根目录下，使用配置好 CUDA 依赖与本地模型缓存的 Python 环境运行：")
code_block(doc, [
    "cd c:\\Users\\张宇恒\\Desktop\\molmo2-video-moderation",
    "export PYTHONIOENCODING=utf-8",
    "export HF_HOME=D:/zyh/hf_cache HF_HUB_OFFLINE=1",
    "PY=\"D:/zyh/anaconda_envs/envs/pytorch/python.exe\"",
    "",
    "# 一键审核 dataset/unclassified/ 全部视频并汇总表格",
    "$PY run.py",
    "",
    "# 单个新视频（中文路径可用，--table 指定表格路径）",
    "$PY run.py --video \"D:\\视频\\新视频.mp4\" --table \"结果.xlsx\"",
])
body(doc, "输出文件：output/<视频名>.json（结构化报告）、output/<视频名>.xlsx（单视频表格）、output/unclassified_report.xlsx（批量汇总表格，共 4 个工作表）。"
          "无 GPU 时可加 --mock 参数运行占位演示模式。")

OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
doc.save(str(OUT_DOCX))
print("saved:", OUT_DOCX)
