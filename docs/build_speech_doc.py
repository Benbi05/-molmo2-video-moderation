# -*- coding: utf-8 -*-
"""把 6 分钟汇报简稿（Markdown）转换为排版好的 Word 文档（.docx，再由 WPS 转 .doc）。"""
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = Path(r"c:\Users\张宇恒\Desktop\molmo2-video-moderation")
SRC = ROOT / "docs" / "ppt_6分钟讲稿.md"
OUT_DOCX = ROOT / "docs" / "基于Molmo2的视频内容审核系统_6分钟汇报讲稿.docx"

INK, BODY, MUTED, PRIMARY = "0F172A", "1E293B", "64748B", "1F4E79"
CN_BODY, CN_HEAD = "宋体", "黑体"


def set_font(run, cn=CN_BODY, ascii_="Times New Roman", size=12, bold=False, color=None, italic=False):
    run.font.name = ascii_
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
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


def shade_cell(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def shade_paragraph(p, fill):
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    pPr.append(shd)


def add_field(paragraph, instr, size=9):
    r1 = paragraph.add_run()
    fc1 = OxmlElement("w:fldChar"); fc1.set(qn("w:fldCharType"), "begin"); r1._r.append(fc1)
    r2 = paragraph.add_run()
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = f" {instr} "; r2._r.append(it)
    r3 = paragraph.add_run()
    fc2 = OxmlElement("w:fldChar"); fc2.set(qn("w:fldCharType"), "separate"); r3._r.append(fc2)
    r4 = paragraph.add_run("1")
    r5 = paragraph.add_run()
    fc3 = OxmlElement("w:fldChar"); fc3.set(qn("w:fldCharType"), "end"); r5._r.append(fc3)
    for r in (r1, r2, r3, r4, r5):
        set_font(r, CN_BODY, "Times New Roman", size, color=MUTED)


def add_rich_text(paragraph, text, size=12, color=BODY, base_bold=False):
    """支持 **粗体** 与 `code` 的简易行内解析。"""
    parts = re.split(r"(\*\*.+?\*\*|`.+?`)", text)
    for part in parts:
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            r = paragraph.add_run(part[2:-2])
            set_font(r, CN_BODY, "Times New Roman", size, bold=True, color=INK)
        elif part.startswith("`") and part.endswith("`"):
            r = paragraph.add_run(part[1:-1])
            set_font(r, CN_BODY, "Consolas", size - 1, bold=base_bold, color=PRIMARY)
        else:
            r = paragraph.add_run(part)
            set_font(r, CN_BODY, "Times New Roman", size, bold=base_bold, color=color)


# ---------------------------------------------------------------- parse md
md = SRC.read_text(encoding="utf-8")
lines = md.splitlines()

title = ""
meta, timing_rows, tip = [], [], ""
sections = []  # (heading, [lines])
cur = None
in_qa = False
qa_items = []
for ln in lines:
    s = ln.strip()
    if s.startswith("# ") and not title:
        title = s[2:].strip(); continue
    if s.startswith("## "):
        h = s[3:].strip()
        if h == "时间分配":
            cur = "__timing__"; continue
        if h.startswith("可能的提问速答"):
            cur = "__qa__"; in_qa = True; continue
        cur = h
        sections.append([h, []])
        continue
    if s.startswith("> ") and cur is None:
        t = s[2:].strip()
        if t.startswith("控时提示"):
            tip = t; continue
        meta.append(t); continue
    if s.startswith("|") and cur == "__timing__":
        cells = [c.strip() for c in s.strip("|").split("|")]
        if cells[0] in ("页码",) or set("".join(cells)) <= set("-: "):
            continue
        timing_rows.append(cells); continue
    if cur == "__qa__":
        if s.startswith("- "):
            qa_items.append(s[2:].strip())
        continue
    if tip == "" and s.startswith("> 控时提示"):
        tip = s[2:].strip(); continue
    if cur and cur not in ("__timing__", "__qa__"):
        if s == "---":
            continue
        sections[-1][1].append(ln)

# 表：页码 -> 用时（给小节标题加用时）
sec_time = {r[0]: r[3] for r in timing_rows}

# ---------------------------------------------------------------- build docx
doc = Document()
sec = doc.sections[0]
sec.page_width = Cm(21.0); sec.page_height = Cm(29.7)
sec.top_margin = Cm(2.2); sec.bottom_margin = Cm(2.2)
sec.left_margin = Cm(2.4); sec.right_margin = Cm(2.4)
sec.header_distance = Cm(1.3); sec.footer_distance = Cm(1.3)

normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(12)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), CN_BODY)

hp = sec.header.paragraphs[0]; hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
r = hp.add_run("基于 Molmo2 的视频内容审核系统 · 6 分钟汇报简稿")
set_font(r, CN_BODY, "Times New Roman", 9, color=MUTED)
fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = fp.add_run("第 "); set_font(r, CN_BODY, "Times New Roman", 9, color=MUTED)
add_field(fp, "PAGE")
r = fp.add_run(" 页  共 "); set_font(r, CN_BODY, "Times New Roman", 9, color=MUTED)
add_field(fp, "NUMPAGES")
r = fp.add_run(" 页"); set_font(r, CN_BODY, "Times New Roman", 9, color=MUTED)

# 标题
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(4); p.paragraph_format.space_after = Pt(4)
r = p.add_run(title); set_font(r, CN_HEAD, "Times New Roman", 18, bold=True, color=INK)
for m in meta:
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(1); p.paragraph_format.line_spacing = 1.15
    r = p.add_run(m.replace("`", "")); set_font(r, CN_BODY, "Times New Roman", 9.5, color=MUTED)

# 时间分配标题
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(10); p.paragraph_format.space_after = Pt(4)
r = p.add_run("时间分配"); set_font(r, CN_HEAD, "Times New Roman", 13, bold=True, color=INK)

# 时间分配表
headers = ["页码", "内容", "字数", "用时", "累计"]
widths = [1.8, 6.0, 1.9, 1.9, 2.2]
table = doc.add_table(rows=len(timing_rows) + 1, cols=5)
table.style = "Table Grid"
table.alignment = WD_TABLE_ALIGNMENT.CENTER
table.autofit = False
tblPr = table._tbl.tblPr
layout = OxmlElement("w:tblLayout"); layout.set(qn("w:type"), "fixed"); tblPr.append(layout)
for ci, h in enumerate(headers):
    cell = table.rows[0].cells[ci]
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    pp = cell.paragraphs[0]; pp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pp.paragraph_format.space_before = Pt(1); pp.paragraph_format.space_after = Pt(1)
    rr = pp.add_run(h); set_font(rr, CN_HEAD, "Times New Roman", 9.5, bold=True, color="FFFFFF")
    shade_cell(cell, PRIMARY)
trPr = table.rows[0]._tr.get_or_add_trPr()
th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true"); trPr.append(th)
for ri, row in enumerate(timing_rows):
    for ci, val in enumerate(row[:5]):
        cell = table.rows[ri + 1].cells[ci]
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        pp = cell.paragraphs[0]
        pp.alignment = WD_ALIGN_PARAGRAPH.CENTER if ci != 1 else WD_ALIGN_PARAGRAPH.LEFT
        pp.paragraph_format.space_before = Pt(0); pp.paragraph_format.space_after = Pt(0)
        pp.paragraph_format.line_spacing = 1.05
        rr = pp.add_run(val); set_font(rr, CN_BODY, "Times New Roman", 9, color=BODY)
        if ri % 2 == 1:
            shade_cell(cell, "F8FAFC")
for row in table.rows:
    trPr2 = row._tr.get_or_add_trPr()
    cs = OxmlElement("w:cantSplit"); cs.set(qn("w:val"), "true"); trPr2.append(cs)
    for ci, w in enumerate(widths):
        row.cells[ci].width = Cm(w)
for ci, w in enumerate(widths):
    table.columns[ci].width = Cm(w)

# 控时提示
if tip:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6); p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.25
    r = p.add_run(tip.replace("**", ""))
    set_font(r, CN_BODY, "Times New Roman", 10, color="7C5A12")
    shade_paragraph(p, "FFFBEB")

# 各页讲稿
for heading, body_lines in sections:
    code = heading.split(" ")[0]
    t = sec_time.get(code)
    htext = f"{heading}（{t}）" if t else heading
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(9); p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(htext); set_font(r, CN_HEAD, "Times New Roman", 12.5, bold=True, color=PRIMARY)
    # 标题下细线
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single"); bottom.set(qn("w:sz"), "4"); bottom.set(qn("w:space"), "1"); bottom.set(qn("w:color"), "CBD5E1")
    pbdr.append(bottom); pPr.append(pbdr)
    for bl in body_lines:
        s = bl.strip()
        if not s:
            continue
        p = doc.add_paragraph()
        if s.startswith("【") and s.endswith("】"):
            p.paragraph_format.space_after = Pt(3); p.paragraph_format.line_spacing = 1.2
            p.paragraph_format.left_indent = Cm(0.2)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(s); set_font(r, CN_BODY, "Times New Roman", 10, color=MUTED, italic=False)
        else:
            p.paragraph_format.space_after = Pt(4); p.paragraph_format.line_spacing = 1.5
            p.paragraph_format.keep_together = True
            r = p.add_run(s); set_font(r, CN_BODY, "Times New Roman", 12, color=BODY)

# 提问速答
if qa_items:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14); p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run("可能的提问速答（备用，不算在 6 分钟内）")
    set_font(r, CN_HEAD, "Times New Roman", 13, bold=True, color=INK)
    for item in qa_items:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.35
        p.paragraph_format.left_indent = Cm(0.5)
        p.paragraph_format.first_line_indent = Cm(-0.35)
        r = p.add_run("• "); set_font(r, CN_BODY, "Times New Roman", 11, bold=True, color=PRIMARY)
        add_rich_text(p, item, size=11, color=BODY)

OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
doc.save(str(OUT_DOCX))
print("saved:", OUT_DOCX, "sections:", len(sections), "timing rows:", len(timing_rows))
