# -*- coding: utf-8 -*-
"""Assemble the English supplementary materials into one Word file (and PDF via to_pdf.sh).

The supplements exist as separate markdown files with inconsistent numbering gaps; this
script merges them, in reading order, into the single "Supplementary Material" document a
journal expects. Wide tables (S1, S2) get landscape sections.

Needs the system Python (python-docx is not in the venv):
    python -X utf8 scripts/build_supplementary_docx.py
    bash scripts/to_pdf.sh supplementary_material_en
"""
from __future__ import annotations

import html
import re
import shutil
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(".").resolve()
D = ROOT / "docs/manuscript_supplementary"
OUT = ROOT / "outputs/paper/supplementary_material_en.docx"
FONT = "Times New Roman"

# (file, landscape)
SECTIONS = [
    ("table_S1_per_seed_performance.md", True),
    ("table_S2_rule_evidence_map.md", True),
    ("reference_standard_construction.md", False),
    ("severity_rubric.md", False),
    ("search_protocol_expanded.en.md", False),
    ("search_protocol.en.md", False),
    ("questionnaire_transparency_S.en.md", False),
    ("methodology_version_table.en.md", False),
    ("tripod_decide_checklist.md", False),
    ("S9_commercial_db_comparison.md", True),
]


def set_font(run, size=None, bold=None, italic=None, mono=False):
    run.font.name = "Consolas" if mono else FONT
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), FONT)
    if size:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def add_runs(par, text, size=10.5, bold=False):
    """**bold**, *italic*, `code`, and [text](url) -> text (url)."""
    text = html.unescape(re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r"\1 (\2)", text))
    for part in re.split(r"(\*\*.+?\*\*|`[^`]+`|(?<!\*)\*(?!\*)[^*\n]+?\*(?!\*))", text):
        if not part:
            continue
        b, i, mono = bold, False, False
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            part, b = part[2:-2], True
        elif part.startswith("`") and part.endswith("`") and len(part) > 2:
            part, mono = part[1:-1], True
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            part, i = part[1:-1], True
        set_font(par.add_run(part), size - 0.5 if mono else size, bold=b, italic=i, mono=mono)


def para(doc, text, size=10.5, indent=False, italic=False, space_after=5, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment, pf.space_after, pf.line_spacing = align, Pt(space_after), 1.2
    if indent:
        pf.left_indent, pf.first_line_indent = Cm(0.6), Cm(-0.4)
    if italic:
        set_font(p.add_run(text), size, italic=True)
    else:
        add_runs(p, text, size)
    return p


def heading(doc, text, level):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before, pf.space_after, pf.line_spacing = Pt(12 if level <= 2 else 8), Pt(5), 1.15
    pf.keep_with_next = True
    # inline markup occurs in headings too (rule ids in backticks, bold class labels)
    add_runs(p, text, {1: 15, 2: 12.5, 3: 11.5}.get(level, 11), bold=True)
    return p


def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def table(doc, rows):
    ncols = max(len(r) for r in rows)
    size = 8.5 if ncols <= 4 else 8 if ncols <= 7 else 7
    t = doc.add_table(rows=1, cols=ncols)
    t.style, t.alignment, t.autofit = "Table Grid", WD_TABLE_ALIGNMENT.CENTER, False
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    t._tbl.tblPr.append(layout)
    lens = [max(6, min(60, max(len(str(r[i])) if i < len(r) else 0 for r in rows))) for i in range(ncols)]
    tot = sum(lens)
    width = 25.0 if doc.sections[-1].orientation == WD_ORIENT.LANDSCAPE else 15.5
    widths = [width * l / tot for l in lens]
    hdr = t.rows[0]
    hdr._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
    for i in range(ncols):
        c = hdr.cells[i]
        c.width = Cm(widths[i])
        c.text = ""
        add_runs(c.paragraphs[0], rows[0][i] if i < len(rows[0]) else "", size, bold=True)
        shade(c, "E8EEF5")
    for row in rows[1:]:
        cells = t.add_row().cells
        for i in range(ncols):
            c = cells[i]
            c.width = Cm(widths[i])
            c.text = ""
            add_runs(c.paragraphs[0], row[i] if i < len(row) else "", size)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def new_section(doc, landscape):
    s = doc.add_section()
    s.orientation = WD_ORIENT.LANDSCAPE if landscape else WD_ORIENT.PORTRAIT
    s.page_width, s.page_height = (Cm(29.7), Cm(21.0)) if landscape else (Cm(21.0), Cm(29.7))
    s.top_margin = s.bottom_margin = Cm(2.0)
    s.left_margin = s.right_margin = Cm(2.0)
    # later sections stay linked to the first section's footer: add the page field only once
    return s


def render(doc, md):
    lines = md.splitlines()
    i = 0
    while i < len(lines):
        l = lines[i].rstrip()
        s = l.strip()
        if not s or s == "---":
            i += 1
            continue
        if s.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                    rows.append(cells)
                i += 1
            if rows:
                table(doc, rows)
            continue
        m = re.match(r"^(#{1,4})\s+(.*)", s)
        if m:
            heading(doc, m.group(2).strip(), len(m.group(1)))
            i += 1
            continue
        if s.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip()[1:].strip())
                i += 1
            para(doc, " ".join(buf), size=9.5, italic=True)
            continue
        m = re.match(r"^([-*]|\d+\.)\s+(.*)", s)
        if m:
            while i < len(lines):
                cur = lines[i].strip()
                mm = re.match(r"^([-*]|\d+\.)\s+(.*)", cur)
                if not mm:
                    break
                para(doc, ("•  " if mm.group(1) in "-*" else mm.group(1) + " ") + mm.group(2), indent=True, space_after=3)
                i += 1
                while i < len(lines) and lines[i].startswith(("  ", "\t")) and lines[i].strip():
                    para(doc, lines[i].strip(), size=9.5, indent=True, space_after=2)
                    i += 1
            continue
        buf = [s]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if (not nxt or nxt.startswith(("#", "|", ">", "- ", "* ", "---")) or re.match(r"^\d+\.\s", nxt)):
                break
            buf.append(nxt)
            i += 1
        para(doc, " ".join(buf))


def main() -> int:
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name, st.font.size = FONT, Pt(10.5)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    s0 = doc.sections[0]
    s0.page_width, s0.page_height = Cm(21.0), Cm(29.7)
    s0.top_margin = s0.bottom_margin = Cm(2.0)
    s0.left_margin = s0.right_margin = Cm(2.0)
    f = s0.footer.paragraphs[0]
    f.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = f.add_run()
    a = OxmlElement("w:fldChar")
    a.set(qn("w:fldCharType"), "begin")
    b = OxmlElement("w:instrText")
    b.text = "PAGE"
    c = OxmlElement("w:fldChar")
    c.set(qn("w:fldCharType"), "end")
    for e in (a, b, c):
        r._r.append(e)
    set_font(r, 9)

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    set_font(p.add_run("Supplementary Material"), 16, bold=True)
    para(doc, "Mingmu: a rule-based food–drug interaction screening prototype for glaucoma pharmacotherapy — "
              "a preliminary safety-focused evaluation", size=11, italic=True, space_after=12)
    para(doc, "Guoqing Wang, Xianglong Yi", size=10.5, space_after=2)
    para(doc, "Contents: S1 per-seed performance matrix · S2 rule–evidence map · S3 reference standard: construction "
              "and uncertainty · S4 interaction severity rubric · S5 expanded novelty-search protocol and results "
              "(S5a original protocol) · S6 clinician questionnaire: items and responses · S7 methodology version "
              "table · S8 TRIPOD+AI and DECIDE-AI compliance checklist · S9 comparison with Micromedex 2.0 "
              "(31 pairs, comparability and per-pair results). Frozen artefacts (rules, prompts, predictions, "
              "scoring code) are provided as a separate reviewer package with a manifest.", size=9.5, space_after=8)

    for k, (name, landscape) in enumerate(SECTIONS):
        path = D / name
        if not path.exists():
            print(f"[supp] MISSING {path}")
            return 1
        new_section(doc, landscape)
        render(doc, path.read_text(encoding="utf-8"))
    doc.save(OUT)
    n_tab = len(doc.tables)
    print(f"[supp] {OUT}  ({OUT.stat().st_size / 1024:.0f} KB, {len(SECTIONS)} supplements, {n_tab} tables)")
    dst = ROOT / "outputs/submission/supplementary/supplementary_material_en.docx"
    shutil.copy2(OUT, dst)
    print(f"[supp] copied -> {dst.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
