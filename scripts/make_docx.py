# -*- coding: utf-8 -*-
"""Render the manuscript markdown into a formatted academic Word document.

Usage:
    python scripts/make_docx.py en
    python scripts/make_docx.py zh

Layout rules (v2.6):
  * A4; portrait body (2.54 / 3.0 / 2.5 cm margins), landscape section for the tables.
  * Body: Times New Roman 12 pt (SimSun for Chinese), 1.5 spacing, justified,
    first-line indent; headings 14/12 pt; references 10.5 pt hanging indent.
  * Exactly one figure per page, and exactly one table per page.
  * Tables carry core columns only, share one width, one font (9 pt) and a shaded header.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION, WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image

ROOT = Path(".").resolve()
P = ROOT / "outputs/paper"
FIG = ROOT / "outputs/figures"

FIGURES = {
    1: FIG / "figure1_architecture.png",
    2: FIG / "figure2_performance.png",
    3: FIG / "figure3_arbiter_behaviour.png",
    4: FIG / "figure4_evaluation_design.png",
    5: FIG / "figure5_failure_modes.png",
}

LANG = sys.argv[1] if len(sys.argv) > 1 else "en"
if LANG == "zh":
    SRC = P / "manuscript.md"
    OUT = P / "manuscript_cn_formatted.docx"
    BODY_FONT, BODY_EA = "Times New Roman", "宋体"
    HEAD_EA = "黑体"
    FIRST_INDENT = Cm(0.85)
    _cn_title_line = SRC.read_text(encoding="utf-8").split("\n", 1)[0]
    TITLE = _cn_title_line.lstrip("# ").strip()
    SUBTITLE = "中文稿 · 2026-12-07（修回稿）"
    L_TABLES, L_FIGS, L_APPX = "表", "图注", "附录 A"
else:
    SRC = P / "manuscript.en.md"
    OUT = P / "manuscript_en_formatted.docx"
    BODY_FONT, BODY_EA = "Times New Roman", "Times New Roman"
    HEAD_EA = "Times New Roman"
    FIRST_INDENT = Cm(0.74)
    # Take the title from the manuscript itself so a retitled revision cannot drift
    # from the hard-coded copy this script used to carry.
    TITLE = SRC.read_text(encoding="utf-8").split("\n", 1)[0].lstrip("# ").strip()
    SUBTITLE = "Revised manuscript"
    L_TABLES, L_FIGS, L_APPX = "Tables", "Figure legends", "Appendix A"

# optional overrides: argv[2] = source md, argv[3] = output docx
if len(sys.argv) > 2 and sys.argv[2].strip():
    SRC = P / sys.argv[2].strip()
if len(sys.argv) > 3 and sys.argv[3].strip():
    OUT = P / sys.argv[3].strip()
    SUBTITLE = SUBTITLE.replace("22 October 2026", "28 October 2026 (language-revised)")

JOIN = "" if LANG == "zh" else " "


def join_lines(parts: list[str]) -> str:
    """Join soft-wrapped Markdown lines into one paragraph.

    Chinese body text needs no inter-word space, so the Chinese build joins with the
    empty string. A wrap that happens to fall between two ASCII tokens must still get
    a space, or the rendered DOCX glues them together (``95% CI`` + ``0.833`` ->
    ``CI0.833``, ``bootstrap`` + ``CI`` -> ``bootstrapCI``). CJK-ASCII and CJK-CJK
    boundaries keep the empty join.
    """
    if JOIN:
        return JOIN.join(parts)
    out = ""
    for part in parts:
        if out:
            left, right = out[-1], part[:1]
            if left.isascii() and left.strip() and right.isascii() and right.strip():
                out += " "
        out += part
    return out

# landscape text width = 29.7 - 2*2.0 ; portrait = 21 - 3.0 - 2.5
W_LAND, W_PORT = 25.7, 15.5


# ---------------------------------------------------------------- styling helpers
def set_run_font(run, size=None, bold=None, italic=None, ea=None, color=None):
    run.font.name = BODY_FONT
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:ascii"), BODY_FONT)
    rFonts.set(qn("w:hAnsi"), BODY_FONT)
    rFonts.set(qn("w:eastAsia"), ea or BODY_EA)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color is not None:
        run.font.color.rgb = color


def add_runs(par, text, size=12, base_bold=False, ea=None):
    """Split **bold** and `code` spans into runs."""
    parts = re.split(r"(\*\*.+?\*\*|`[^`]+`|\*[^*\n]+?\*)", text)
    for part in parts:
        if not part:
            continue
        bold = base_bold
        mono = italic = False
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            part = part[2:-2]
            bold = True
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            part = part[1:-1]
            italic = True
        elif part.startswith("`") and part.endswith("`") and len(part) > 2:
            part = part[1:-1]
            mono = True
        run = par.add_run(part)
        set_run_font(run, size=size - 0.5 if mono else size, bold=bold, italic=italic, ea=ea)
        if mono:
            rPr = run._element.get_or_add_rPr()
            rFonts = rPr.find(qn("w:rFonts"))
            if rFonts is None:
                rFonts = OxmlElement("w:rFonts")
                rPr.append(rFonts)
            rFonts.set(qn("w:ascii"), "Consolas")
            rFonts.set(qn("w:hAnsi"), "Consolas")


def para(doc, text="", size=12, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=True,
         space_before=0, space_after=6, bold=False, ea=None, keep_next=False,
         page_break=False):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = align
    pf.line_spacing = 1.5 if size >= 11 else 1.25
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.first_line_indent = FIRST_INDENT if indent else None
    pf.keep_with_next = keep_next
    pf.page_break_before = page_break
    if text:
        add_runs(p, text, size=size, base_bold=bold, ea=ea)
    return p


def heading(doc, text, level=1, page_break=False):
    size = 14 if level == 1 else 12
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(14 if level == 1 else 10)
    pf.space_after = Pt(6 if level == 1 else 4)
    pf.line_spacing = 1.2
    pf.keep_with_next = True
    pf.page_break_before = page_break
    run = p.add_run(text)
    set_run_font(run, size=size, bold=True, ea=HEAD_EA)
    return p


def shade(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    tcPr.append(shd)


def col_widths(rows, total_cm):
    n = len(rows[0])
    lens = []
    for i in range(n):
        m = max((len(str(r[i])) if i < len(r) else 0) for r in rows)
        lens.append(max(6, min(58, m)))
    s = sum(lens)
    return [total_cm * l / s for l in lens]


def add_table(doc, rows, total_cm):
    header, body = rows[0], rows[1:]
    ncols = max(len(r) for r in rows)
    table = doc.add_table(rows=1, cols=ncols)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    tblPr = table._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)
    widths = col_widths(rows, total_cm)
    for i, w in enumerate(widths):
        table.columns[i].width = Cm(w)

    hdr = table.rows[0]
    trPr = hdr._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    for i in range(ncols):
        cell = hdr.cells[i]
        cell.width = Cm(widths[i])
        cell.text = ""
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        add_runs(p, header[i] if i < len(header) else "", size=9, base_bold=True)
        shade(cell, "E8EEF5")
    for row in body:
        cells = table.add_row().cells
        for i in range(ncols):
            cell = cells[i]
            cell.width = Cm(widths[i])
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            val = row[i] if i < len(row) else ""
            add_runs(p, val if str(val).strip() else "—", size=9)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return table


def add_page_number(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    f1 = OxmlElement("w:fldChar")
    f1.set(qn("w:fldCharType"), "begin")
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = "PAGE"
    f2 = OxmlElement("w:fldChar")
    f2.set(qn("w:fldCharType"), "end")
    run._r.append(f1)
    run._r.append(it)
    run._r.append(f2)
    set_run_font(run, size=9)


# ---------------------------------------------------------------- parse
lines = SRC.read_text(encoding="utf-8").splitlines()

blocks = []
i = 0
in_legends = False
in_refs = False
while i < len(lines):
    line = lines[i].rstrip()
    if not line.strip():
        i += 1
        continue
    if line.startswith("# "):
        i += 1
        continue
    if line.strip() == "---":
        blocks.append(("sep", None))
        i += 1
        continue
    if line.startswith("## "):
        text = line[3:].strip()
        blocks.append(("h1", text))
        in_legends = text.startswith(L_FIGS)
        in_refs = text in ("References", "参考文献")
        i += 1
        continue
    if line.startswith("### "):
        blocks.append(("h2", line[4:].strip()))
        i += 1
        continue
    if line.startswith("|"):
        rows = []
        while i < len(lines) and lines[i].lstrip().startswith("|"):
            raw = lines[i].strip().strip("|")
            cells = [c.strip() for c in raw.split("|")]
            if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                rows.append(cells)
            i += 1
        blocks.append(("table", rows))
        continue
    if in_refs:  # Harvard 文献表：一行一条，悬挂缩进
        blocks.append(("ref", line.strip()))
        i += 1
        continue
    buf = [line.strip()]
    i += 1
    while i < len(lines):
        nxt = lines[i]
        if (not nxt.strip()) or nxt.startswith("#") or nxt.lstrip().startswith("|") or nxt.strip() == "---":
            break
        buf.append(nxt.strip())
        i += 1
    blocks.append(("p", join_lines(buf)))

# ---------------------------------------------------------------- tables (core columns only)
TABLE_FILES = [
    "table1_registry.md", "table2_rules.md", "table3_validation.md",
    "table4_failure_root_cause.md", "table5_performance.md", "table6_ablation.md",
]
TABLE_ZH = {
    "table1_registry.md": "表 1. 注册表覆盖",
    "table2_rules.md": "表 2. 规则目录（16 条规则）",
    "table3_validation.md": "表 3. 各评估层参考标签分布",
    "table4_failure_root_cause.md": "表 4. case 级不一致条目与根因",
    "table5_performance.md": "表 5. 各评估层 × 方法性能",
    "table6_ablation.md": "表 6. 组件消融",
}
TRIM = {
    "table1_registry.md": ["Side", "Entries", "With mechanism flags", "Source"],
    "table2_rules.md": ["rule_id", "severity", "interaction_class", "evidence_directness",
                       "route_basis", "citation_count"],
    "table3_validation.md": ["Layer", "Role", "Level / status", "Cases", "Reference provenance"],
    "table4_failure_root_cause.md": ["#", "Pair", "Error", "Reference → majority", "Root cause"],
    "table5_performance.md": ["Layer", "Method", "Accuracy", "Sensitivity (HIGH)", "Under-warning", "Unknown rate", "Specificity"],
    "table6_ablation.md": ["Configuration", "Layer", "Accuracy", "Sensitivity (HIGH)", "Under-warning"],
}
ROOT_CAUSE_SHORT = {
    "arbiter downgrade (KG-integrated arbiter is more active in the downgrading direction)": "arbiter downgrade",
    "arbiter upgrade above catalogue severity (over-warning)": "arbiter upgrade",
    "rule-level under-grading: catalogue severity or escalation gap (patient-factor annotation)": "rule under-grading",
    "rule-level over-grading (rule fires above the reference on a no-interaction pair)": "rule over-grading",
}
ERROR_SHORT = {"FN_under_warning": "FN", "FP_over_warning": "FP"}


def trim_rows(fn, rows):
    cols = TRIM.get(fn)
    if not cols:
        return rows
    hdr = rows[0]
    idx = [hdr.index(c) for c in cols if c in hdr]
    out = [[r[i] if i < len(r) else "" for i in idx] for r in rows]
    if fn.startswith("table4"):
        for r in out[1:]:
            r[1] = re.sub(r"\s*\(`[^`]+`\)", "", r[1])
            r[2] = ERROR_SHORT.get(r[2], r[2])
            r[4] = ROOT_CAUSE_SHORT.get(r[4], r[4])
    return out


table_blocks = []
for fn in TABLE_FILES:
    path = ROOT / "outputs/tables" / fn
    if not path.exists():
        continue
    raw_lines = path.read_text(encoding="utf-8").splitlines()
    tlines = [l.rstrip() for l in raw_lines if l.strip()]
    title = TABLE_ZH.get(fn, tlines[0].lstrip("# ").strip()) if LANG == "zh" else tlines[0].lstrip("# ").strip()
    table_blocks.append(("h2", title))
    rows = []
    t_end = -1
    for k, l in enumerate(raw_lines):
        if l.lstrip().startswith("|"):
            t_end = k
            raw = l.strip().strip("|")
            cells = [c.strip() for c in raw.split("|")]
            if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                rows.append(cells)
    if rows:
        table_blocks.append(("table", trim_rows(fn, rows)))
        # 表下脚注必须进 Word：† ‡ 标注说明、by construction、30 = 29 + 1 都写在脚注里。
        # 空行分段，段内换行接空格；"- " 列表项排版成短横。
        note_paras, buf = [], []
        for l in raw_lines[t_end + 1:] + [""]:
            if l.strip():
                buf.append(l.strip())
            elif buf:
                note_paras.append(" ".join(buf))
                buf = []
        table_blocks.append(("tnote", note_paras))

idx = next((k for k, (kind, payload) in enumerate(blocks)
            if kind == "h1" and payload.startswith(L_APPX)), len(blocks))
blocks[idx:idx] = [("h1", L_TABLES)] + table_blocks

# ---------------------------------------------------------------- build
doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.top_margin, sec.bottom_margin = Cm(2.54), Cm(2.54)
sec.left_margin, sec.right_margin = Cm(3.0), Cm(2.5)

style = doc.styles["Normal"]
style.font.name = BODY_FONT
style.font.size = Pt(12)
style.element.rPr.rFonts.set(qn("w:eastAsia"), BODY_EA)
add_page_number(sec)

p = doc.add_paragraph()
p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(6)
p.paragraph_format.space_after = Pt(6)
p.paragraph_format.line_spacing = 1.25
run = p.add_run(TITLE)
set_run_font(run, size=16, bold=True, ea=HEAD_EA)

p = doc.add_paragraph()
p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(14)
run = p.add_run(SUBTITLE)
set_run_font(run, size=9.5, italic=True)
run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

pending_fig = None
first_table = True
first_fig = True
in_landscape = False
for kind, payload in blocks:
    if kind == "h1":
        if payload == L_TABLES:
            ns = doc.add_section(WD_SECTION.NEW_PAGE)
            ns.orientation = WD_ORIENT.LANDSCAPE
            ns.page_width, ns.page_height = Cm(29.7), Cm(21)
            ns.top_margin = ns.bottom_margin = Cm(2.2)
            ns.left_margin = ns.right_margin = Cm(2.0)
            in_landscape = True
        elif payload.startswith(L_APPX):
            ns = doc.add_section(WD_SECTION.NEW_PAGE)
            ns.orientation = WD_ORIENT.PORTRAIT
            ns.page_width, ns.page_height = Cm(21), Cm(29.7)
            ns.top_margin = ns.bottom_margin = Cm(2.54)
            ns.left_margin, ns.right_margin = Cm(3.0), Cm(2.5)
            in_landscape = False
        heading(doc, payload, 1, page_break=payload.startswith(L_FIGS))
        if payload.startswith(L_FIGS):
            pending_fig = "legends"
    elif kind == "h2":
        h = heading(doc, payload, 2)
        if payload.startswith(("Table ", "表 ")):
            if first_table:
                first_table = False
                h.paragraph_format.space_before = Pt(0)
            else:
                h.paragraph_format.page_break_before = True
                h.paragraph_format.space_before = Pt(0)
    elif kind == "sep":
        continue
    elif kind == "table":
        if payload:
            add_table(doc, payload, W_LAND if in_landscape else W_PORT)
    elif kind == "tnote":
        for nline in payload:
            if nline.startswith("- "):
                nline = "– " + nline[2:]
            para(doc, nline, size=9, indent=False, space_after=4)
    elif kind == "ref":
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.line_spacing = 1.25
        pf.space_after = Pt(4)
        pf.left_indent = Cm(0.85)
        pf.first_line_indent = Cm(-0.85)
        pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
        add_runs(p, payload, size=10.5)
    elif kind == "p":
        text = payload
        if pending_fig == "legends":
            m = re.match(r"^(?:Figure|图)\s*(\d)\.", text.lstrip("*").strip())
            if m:
                n = int(m.group(1))
                img = FIGURES.get(n)
                if img and img.exists():
                    w_px, h_px = Image.open(img).size
                    max_w, max_h = 15.5, 11.6
                    width = min(max_w, max_h * w_px / h_px)
                    pic = doc.add_paragraph()
                    pic.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    pic.paragraph_format.space_before = Pt(0 if first_fig else 6)
                    pic.paragraph_format.space_after = Pt(8)
                    pic.paragraph_format.page_break_before = not first_fig
                    pic.paragraph_format.keep_with_next = True
                    first_fig = False
                    pic.add_run().add_picture(str(img), width=Cm(width))
            para(doc, text, size=10.5, indent=False, space_after=5)
        elif text.startswith("**Keywords") or text.startswith("**关键词"):
            para(doc, text, indent=False)
        elif re.match(r"^\[\d+\]", text):
            p = doc.add_paragraph()
            pf = p.paragraph_format
            pf.line_spacing = 1.25
            pf.space_after = Pt(4)
            pf.left_indent = Cm(0.85)
            pf.first_line_indent = Cm(-0.85)
            pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
            add_runs(p, text, size=10.5)
        else:
            para(doc, text)

# drop trailing empty paragraphs
body = doc.element.body
for child in list(body)[::-1]:
    if child.tag == qn("w:sectPr"):
        continue
    if child.tag == qn("w:p") and not "".join(child.itertext()).strip():
        body.remove(child)
        continue
    break

doc.save(OUT)
print(f"[docx] {OUT}  ({OUT.stat().st_size/1024:.0f} KB)")
