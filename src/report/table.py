"""审核报告导出为 Excel 表格（.xlsx）。

演示 / 归档用：一份工作簿包含 4 个工作表
- 审核结论：一行一个审核对象（文件、时长、处置结论、命中类别、最高严重度、敏感词、审核时间）
- 类别判定明细：全部类别逐个列出（严重度、置信度、证据时间戳与描述）
- 敏感词命中：文本分支命中的敏感词明细
- 文本内容：语音转写与字幕文本

依赖 openpyxl（纯 Python，无需 GPU；无 GPU / --mock 时同样可导出）。
"""
from __future__ import annotations

import logging
import math
from datetime import datetime
from pathlib import Path
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from ..detect.schemas import Report
from .report import ACTION_LABELS

try:
    from ..config import get_categories
except Exception:  # pragma: no cover - 配置缺失时退回报告内类别
    get_categories = None

log = logging.getLogger(__name__)

FONT = "微软雅黑"
HEADER_FILL = PatternFill("solid", fgColor="1F4E79")
HEADER_FONT = Font(name=FONT, bold=True, color="FFFFFF", size=11)
TITLE_FONT = Font(name=FONT, bold=True, size=15, color="0F172A")
SUB_FONT = Font(name=FONT, size=10, color="64748B")
BODY_FONT = Font(name=FONT, size=10.5, color="1E293B")
THIN = Side(style="thin", color="CBD5E1")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

# 处置结论配色：拦截=浅红，复核=浅黄，通过=浅绿
ACTION_STYLES = {
    "block": ("F8CBAD", "C00000"),
    "review": ("FFE699", "7F6000"),
    "pass": ("C6EFCE", "006100"),
}
SEVERITY_COLORS = {
    "high": "C00000", "hit": "C00000", "medium": "C65911",
    "low": "806000", "none": "808080",
}


def _cell_text(v: Any) -> str:
    return "" if v is None else str(v)


def _set_row_height(ws, row_idx: int, values: list[Any], widths: list[int], wrap_cols: set[int]) -> None:
    """按换行列的文本长度粗略估算行高，避免打开后内容被裁一半。"""
    lines = 1
    for i in wrap_cols:
        if i - 1 >= len(values) or i - 1 >= len(widths):
            continue
        text = _cell_text(values[i - 1])
        if not text:
            continue
        # 中文字符占约 2 个宽度单位
        units = sum(2 if ord(ch) > 127 else 1 for ch in text)
        cap = max(widths[i - 1] - 2, 4)
        lines = max(lines, math.ceil(units / cap))
    ws.row_dimensions[row_idx].height = max(20, min(lines * 16 + 4, 160))


def _write_table(
    wb: Workbook,
    sheet_name: str,
    title: str,
    subtitle: str,
    headers: list[str],
    rows: list[list[Any]],
    widths: list[int],
    wrap_cols: set[int] | None = None,
    center_cols: set[int] | None = None,
) -> Any:
    wrap_cols = wrap_cols or set()
    center_cols = center_cols or set()
    ws = wb.create_sheet(sheet_name)
    ncols = len(headers)

    # 标题 + 副标题（合并单元格）
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ncols)
    ws.cell(row=1, column=1, value=title).font = TITLE_FONT
    ws.cell(row=1, column=1).alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[1].height = 26
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=ncols)
    ws.cell(row=2, column=1, value=subtitle).font = SUB_FONT
    ws.cell(row=2, column=1).alignment = Alignment(horizontal="left", vertical="center")

    # 表头
    header_row = 3
    for c, h in enumerate(headers, start=1):
        cell = ws.cell(row=header_row, column=c, value=h)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER
    ws.row_dimensions[header_row].height = 22

    # 数据
    for r, values in enumerate(rows, start=header_row + 1):
        for c, v in enumerate(values, start=1):
            cell = ws.cell(row=r, column=c, value=v)
            cell.font = BODY_FONT
            cell.border = BORDER
            if c in wrap_cols:
                cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
            elif c in center_cols:
                cell.alignment = Alignment(horizontal="center", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="left", vertical="center")
        _set_row_height(ws, r, values, widths, wrap_cols)

    for c, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(c)].width = w

    ws.freeze_panes = ws.cell(row=header_row + 1, column=1)
    ws.sheet_view.showGridLines = False
    return ws


def _all_categories(reports: list[Report]) -> list[tuple[str, str]]:
    """全部类别的 (id, 中文名)；优先读 taxonomy，读不到则用报告里出现的类别。"""
    if get_categories is not None:
        try:
            return [(c["id"], c["name"]) for c in get_categories()]
        except Exception:
            pass
    seen: dict[str, str] = {}
    for rep in reports:
        for cv in rep.categories:
            seen.setdefault(cv.category, cv.name)
    return list(seen.items())


def save_table(
    reports: Report | list[Report],
    out_path: str | Path,
    generated_at: str | None = None,
) -> Path:
    """把一条或多条审核报告导出为 Excel 表格，返回保存路径。"""
    if isinstance(reports, Report):
        reports = [reports]
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    ts = generated_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # 汇总处置结论：取最严重的动作
    order = {"block": 0, "review": 1, "pass": 2}
    overall = min((r.action for r in reports), key=lambda a: order.get(a, 9), default="pass")
    subtitle = f"生成时间：{ts}　|　审核对象数：{len(reports)}　|　总体处置结论：{ACTION_LABELS.get(overall, overall)}"

    wb = Workbook()
    wb.remove(wb.active)

    # ---------------- Sheet 1: 审核结论 ----------------
    headers1 = ["序号", "审核对象", "时长(秒)", "窗口数", "处置结论", "命中类别",
                "最高严重度", "置信度", "敏感词命中", "语音转写摘要", "审核时间"]
    rows1: list[list[Any]] = []
    for i, rep in enumerate(reports, start=1):
        flagged = rep.categories
        hit_cats = "；".join(f"{cv.name}({cv.severity})" for cv in flagged) or "—"
        top_sev = flagged[0].severity if flagged else "none"
        top_conf = round(float(flagged[0].confidence), 2) if flagged else "—"
        words = "；".join(f'{m["word"]}({m["category"]}/{m["severity"]})' for m in rep.text_matches) or "—"
        transcript = (rep.transcript or "").replace("\n", " ").strip()
        if len(transcript) > 80:
            transcript = transcript[:80] + "…"
        rows1.append([
            i, rep.video, round(rep.duration, 2), rep.window_count,
            ACTION_LABELS.get(rep.action, rep.action), hit_cats, top_sev, top_conf,
            words, transcript or "—", ts,
        ])
    ws1 = _write_table(
        wb, "审核结论", "视频内容审核结果表", subtitle, headers1, rows1,
        widths=[6, 46, 9, 8, 11, 28, 11, 9, 26, 36, 20],
        wrap_cols={2, 6, 9, 10}, center_cols={1, 3, 4, 5, 7, 8},
    )
    # 处置结论 / 严重度着色
    for r, rep in enumerate(reports, start=4):
        fill, color = ACTION_STYLES.get(rep.action, ("FFFFFF", "1E293B"))
        cell = ws1.cell(row=r, column=5)
        cell.fill = PatternFill("solid", fgColor=fill)
        cell.font = Font(name=FONT, size=10.5, bold=True, color=color)
        sev_cell = ws1.cell(row=r, column=7)
        sev_cell.font = Font(name=FONT, size=10.5, bold=True,
                             color=SEVERITY_COLORS.get(str(sev_cell.value), "1E293B"))

    # ---------------- Sheet 2: 类别判定明细 ----------------
    cats = _all_categories(reports)
    headers2 = ["审核对象", "类别ID", "类别名称", "严重度", "置信度", "证据时间戳(秒)", "证据描述"]
    rows2: list[list[Any]] = []
    for rep in reports:
        by_id = {cv.category: cv for cv in rep.categories}
        for cid, cname in cats:
            cv = by_id.get(cid)
            if cv is None:
                rows2.append([rep.video, cid, cname, "none", "—", "", ""])
                continue
            times = ", ".join(f"{ev.t:g}" for ev in cv.evidence) or ""
            descs = "；".join(ev.desc for ev in cv.evidence if ev.desc)
            rows2.append([
                rep.video, cid, cname, cv.severity, round(float(cv.confidence), 2),
                times, descs or "—",
            ])
    ws2 = _write_table(
        wb, "类别判定明细", "类别判定明细（全部类别逐项）", subtitle, headers2, rows2,
        widths=[44, 14, 12, 10, 9, 18, 64],
        wrap_cols={1, 7}, center_cols={2, 3, 4, 5, 6},
    )
    for r, values in enumerate(rows2, start=4):
        sev_cell = ws2.cell(row=r, column=4)
        sev_cell.font = Font(name=FONT, size=10.5, bold=str(values[3]) != "none",
                             color=SEVERITY_COLORS.get(str(values[3]), "1E293B"))

    # ---------------- Sheet 3: 敏感词命中 ----------------
    headers3 = ["审核对象", "类别", "敏感词", "严重度"]
    rows3: list[list[Any]] = []
    for rep in reports:
        for m in rep.text_matches:
            rows3.append([rep.video, m.get("category", ""), m.get("word", ""), m.get("severity", "")])
    if not rows3:
        rows3 = [["（无敏感词命中）", "—", "—", "—"]]
    _write_table(
        wb, "敏感词命中", "敏感词命中明细", subtitle, headers3, rows3,
        widths=[46, 16, 18, 10], center_cols={2, 4},
    )

    # ---------------- Sheet 4: 文本内容 ----------------
    headers4 = ["审核对象", "语音转写 / 输入文本", "字幕文本"]
    rows4: list[list[Any]] = []
    for rep in reports:
        rows4.append([
            rep.video,
            (rep.transcript or "—").strip() or "—",
            (rep.subtitle or "—").strip() or "—",
        ])
    _write_table(
        wb, "文本内容", "语音转写与字幕文本", subtitle, headers4, rows4,
        widths=[46, 70, 46], wrap_cols={2, 3},
    )

    try:
        wb.save(out_path)
    except PermissionError:
        # 目标表格正被 Excel / WPS 打开时 Windows 会拒绝写入：另存为带时间戳的文件，避免整批结果丢失
        alt = out_path.with_name(
            f"{out_path.stem}_{datetime.now().strftime('%Y%m%d_%H%M%S')}{out_path.suffix}"
        )
        wb.save(alt)
        log.warning("表格被占用（%s），已另存为：%s", out_path, alt)
        return alt
    return out_path
