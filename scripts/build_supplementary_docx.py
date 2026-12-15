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
    ("methodology_provenance_table.en.md", False),
    ("tripod_decide_checklist.md", False),
    ("S9_commercial_db_comparison.md", True),
    ("S10_faers_signal_scan.md", True),
    ("reference_grading_dossier.md", True),
]


def set_font(run, size=None, bold=None, italic=None, mono=False, strike=False):
    run.font.name = "Consolas" if mono else FONT
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), FONT)
    if size:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if strike:
        run.font.strike = True


def add_runs(par, text, size=10.5, bold=False, mono_ok=True, italic=False):
    """**bold**, *italic*, `code`, and [text](url) -> text (url); spans may nest."""
    text = html.unescape(re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r"\1 (\2)", text))
    text = re.sub(r"``([^`]+)``", r"`\1`", text)  # S2 writes rule ids as double-backtick code
    for part in re.split(r"(\*\*.+?\*\*|`[^`]+`|(?<!\*)\*(?!\*)[^*\n]+?\*(?!\*))", text):
        if not part:
            continue
        if part.startswith("~~") and part.endswith("~~") and len(part) > 4:
            set_font(par.add_run(part[2:-2]), size, bold=bold, italic=italic, strike=True)
        elif part.startswith("**") and part.endswith("**") and len(part) > 4:
            add_runs(par, part[2:-2], size, True, mono_ok, italic)
        elif part.startswith("`") and part.endswith("`") and len(part) > 2:
            mono = mono_ok
            set_font(par.add_run(part[1:-1]), size - 0.5 if mono else size,
                     bold=bold, italic=italic, mono=mono)
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            add_runs(par, part[1:-1], size, bold, mono_ok, True)
        else:
            set_font(par.add_run(part), size, bold=bold, italic=italic)


def para(doc, text, size=10.5, indent=False, italic=False, space_after=5,
         align=WD_ALIGN_PARAGRAPH.LEFT, line=1.15):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment, pf.space_after, pf.line_spacing = align, Pt(space_after), line
    if indent:
        pf.left_indent, pf.first_line_indent = Cm(0.6), Cm(-0.4)
    if italic:
        add_runs(p, text, size, italic=True)
    else:
        add_runs(p, text, size)
    return p


def heading(doc, text, level):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before, pf.space_after, pf.line_spacing = Pt(12 if level <= 2 else 8), Pt(4), 1.15
    pf.keep_with_next = True
    # inline markup occurs in headings too (rule ids in backticks, bold class labels)
    add_runs(p, text, {1: 13.5, 2: 12, 3: 11.5}.get(level, 11), bold=True)
    return p


# --- three-line tables, as in the manuscript -------------------------------------------
try:
    from PIL import ImageFont
    _ARIAL = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 100)
except Exception:
    ImageFont = None
    _ARIAL = None
try:
    _TIMES_BOLD = ImageFont.truetype(r"C:\Windows\Fonts\timesbd.ttf", 100) if ImageFont else None
except Exception:
    _TIMES_BOLD = None

_TOKEN_MAX_CM = 4.8


def _text_cm(s, pt):
    s = re.sub(r"[*`]", "", str(s))
    if _ARIAL is not None:
        return _ARIAL.getlength(s) / 100 * pt / 72 * 2.54
    return len(s) * 0.5 * pt / 72 * 2.54


def _bold_cm(s, pt):
    """Width of a bold Times word: table headers are rendered bold in Word."""
    s = re.sub(r"[*`]", "", str(s))
    if _TIMES_BOLD is not None:
        return _TIMES_BOLD.getlength(s) / 100 * pt / 72 * 2.54
    return _text_cm(s, pt) * 1.12


def _col_widths(rows, total, pt):
    """Column widths: every column's longest unbreakable token first, then proportional growth."""
    n = max(len(r) for r in rows)
    mins, wants = [], []
    for i in range(n):
        col = [str(r[i]) if i < len(r) else "" for r in rows]
        longest = min(_TOKEN_MAX_CM, max((_text_cm(t, pt) for c in col
                                          for t in re.split(r"[\s\-\u2013\u2014]+", c)), default=0.0))
        mean = sum(len(c) for c in col) / len(col)  # header included: it sets a floor for the column
        want = max(longest, min(0.45 * total, _text_cm("x" * min(40, max(14, int(mean))), pt)))
        mins.append(longest + 0.26)
        wants.append(want + 0.26)
    smin, swant = sum(mins), sum(wants)
    if smin >= total:          # tokens alone overflow: shrink everything in proportion
        widths = [m * total / smin for m in mins]
        # Keep the bold header's longest word on one line (0.21 cm = the two 57-twip
        # cell margins); otherwise LibreOffice breaks e.g. "Interaction" as
        # "Interactio\nn class" in the wide S2 table.
        floors = []
        for i in range(n):
            header = str(rows[0][i]) if i < len(rows[0]) else ""
            words = [w for w in re.split(r"[\s\-\u2013\u2014]+", header) if w]
            floors.append(max((_bold_cm(w, pt) for w in words), default=0.0) + 0.21)
        deficit = sum(max(0.0, f - w) for f, w in zip(floors, widths))
        if deficit > 0:
            slack = [max(0.0, w - f) for w, f in zip(widths, floors)]
            pool = sum(slack)
            if pool > deficit:
                widths = [f if w < f else w - deficit * s / pool
                          for w, f, s in zip(widths, floors, slack)]
        return widths
    if swant <= total:         # room to spare: grow every column in proportion
        return [w * total / swant for w in wants]
    room, pool = total - smin, swant - smin
    return [m + room * (w - m) / pool for m, w in zip(mins, wants)]


def _rule(tag, sz):
    el = OxmlElement(f"w:{tag}")
    el.set(qn("w:val"), "single")
    el.set(qn("w:sz"), str(sz))
    el.set(qn("w:space"), "0")
    el.set(qn("w:color"), "000000")
    return el


def table(doc, rows):
    ncols = max(len(r) for r in rows)
    landscape = doc.sections[-1].orientation == WD_ORIENT.LANDSCAPE
    total = 25.7 if landscape else 16.9
    # BUILD-01: identify the DECIDE-AI checklist before sizing the table.
    is_decide = (ncols == 4 and str(rows[0][0]).strip() == "Item"
                 and len(rows) > 5 and str(rows[1][0]).strip().startswith("1. Care context"))
    is_still_open = (ncols == 3 and str(rows[0][0]).strip() == "Item"
                     and str(rows[0][1]).strip() == "Why")
    # 8.2 pt for the 13-row DECIDE-AI table, and 8.0 pt for the closing "What is
    # still open" table, so both fit the page before the S9 section break and no
    # blank page is produced.
    pt = 8.0 if is_still_open else 8.2 if is_decide else 8.5 if ncols <= 4 else 8 if ncols <= 7 else 7
    t = doc.add_table(rows=1, cols=ncols)
    t.alignment, t.autofit = WD_TABLE_ALIGNMENT.CENTER, False
    tblPr = t._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for tag in ("top", "left", "bottom", "right", "insideH", "insideV"):
        if tag in ("top", "bottom"):
            borders.append(_rule(tag, 12))
        else:
            el = OxmlElement(f"w:{tag}")
            el.set(qn("w:val"), "nil")
            borders.append(el)
    tblPr.append(borders)
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)
    mar = OxmlElement("w:tblCellMar")
    for side in ("left", "right"):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:w"), "57")  # 0.10 cm
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tblPr.append(mar)
    widths = _col_widths(rows, total, pt)
    # BUILD-01: in the DECIDE-AI table the item "11. Uncertainty of the reference"
    # needs ~3.2 cm at 8.2 pt. The computed width (3.29 cm) wraps it, so give that
    # one column a little room and rescale the rest. Do not touch the TRIPOD table:
    # it already fits its page and widening it pushes rows onto a new page.
    if is_decide and widths[0] < 4.0:
        widths[0] = 4.0
        rest = total - widths[0]
        rest_old = sum(widths[1:])
        widths[1:] = [w * rest / rest_old for w in widths[1:]]
    for i, w in enumerate(widths):
        t.columns[i].width = Cm(w)
    hdr = t.rows[0]
    trPr = hdr._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    # The long checklist tables are the exception to "rows do not split":
    # allowing a row to break across a page prevents LibreOffice from dropping
    # the remainder of the table, or emitting a blank page at the section break
    # that follows S8 (BUILD-01).
    split_ok = str(rows[0][0]).strip() == "Item" and len(rows) > 10
    if not split_ok:
        trPr.append(OxmlElement("w:cantSplit"))
    for i in range(ncols):
        c = hdr.cells[i]
        c.width = Cm(widths[i])
        c.text = ""
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        add_runs(p, rows[0][i] if i < len(rows[0]) else "", pt, bold=True, mono_ok=False)
        tcPr = c._tc.get_or_add_tcPr()
        head_rule = OxmlElement("w:tcBorders")
        head_rule.append(_rule("bottom", 6))
        tcPr.append(head_rule)
    for row in rows[1:]:
        cells = t.add_row().cells
        if not split_ok:
            t.rows[-1]._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for i in range(ncols):
            c = cells[i]
            c.width = Cm(widths[i])
            c.text = ""
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            val = row[i] if i < len(row) else ""
            add_runs(p, val if str(val).strip() else "—", pt, mono_ok=False)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def new_section(doc, landscape):
    # A table() call leaves a small spacer paragraph behind. If it lands at the
    # bottom of a page, the following section break creates an entirely blank
    # page (BUILD-01). Drop trailing empty paragraphs before the break.
    body = doc.element.body
    for child in list(body)[::-1]:
        if child.tag == qn("w:p") and not "".join(child.itertext()).strip():
            body.remove(child)
            continue
        break
    s = doc.add_section()
    # python-docx puts the section break in a trailing empty paragraph. If the
    # preceding table ends at the bottom of the page, that paragraph is pushed to
    # the next page and the new section starts one page later, leaving a blank
    # page. Shrink the break paragraph to a 1 pt mark with no spacing (BUILD-01).
    for p in reversed(doc.paragraphs):
        if p._p.pPr is not None and p._p.pPr.find(qn("w:sectPr")) is not None:
            pf = p.paragraph_format
            pf.space_before = pf.space_after = Pt(0)
            pf.line_spacing = 1.0
            pPr = p._p.get_or_add_pPr()
            rPr = pPr.find(qn("w:rPr"))
            if rPr is None:
                rPr = OxmlElement("w:rPr")
                pPr.append(rPr)
            sz = OxmlElement("w:sz")
            sz.set(qn("w:val"), "2")  # 1 pt paragraph mark
            rPr.append(sz)
            break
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
        if s.startswith("```"):
            # fenced block: monospaced, one line per paragraph, no spacing between lines
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                p = doc.add_paragraph()
                pf = p.paragraph_format
                pf.space_after, pf.line_spacing = Pt(0), 1.0
                pf.left_indent = Cm(0.4)
                set_font(p.add_run(lines[i].rstrip()), 8.5, mono=True)
                i += 1
            i += 1
            doc.add_paragraph().paragraph_format.space_after = Pt(4)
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
            htext = m.group(2).strip()
            p = heading(doc, htext, len(m.group(1)))
            # BUILD-01: the DECIDE-AI checklist is 13 rows and starts near the
            # bottom of the TRIPOD page; force it to a fresh page so the whole
            # table is laid out and none of its rows is lost at the page break.
            if htext.upper().startswith("DECIDE-AI"):
                p.paragraph_format.page_break_before = True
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
                text = mm.group(2)
                i += 1
                # Continuation lines are soft wraps of the same item: join them so that
                # bold or code spans crossing the wrap are not left as literal markup.
                while i < len(lines) and lines[i].startswith(("  ", "\t")) and lines[i].strip():
                    text += " " + lines[i].strip()
                    i += 1
                para(doc, ("•  " if mm.group(1) in "-*" else mm.group(1) + " ") + text,
                     indent=True, space_after=3)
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
    # NEJM style: the page number sits at the top right, as in the manuscript.
    f = s0.header.paragraphs[0]
    f.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    f.paragraph_format.space_after = Pt(0)
    set_font(f.add_run("Page "), 9)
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
              "(S5a original protocol) · S6 clinician questionnaire: items and responses · S7 methodology provenance "
              "table · S8 TRIPOD+AI and DECIDE-AI compliance checklist · S9 comparison with commercial resources "
              "(Micromedex 2.0, 31 pairs; Lexicomp second-resource check, all 31 items (30 distinct pairs)) · "
              "S10 FAERS signal scan of the 473 rule-firing pairs. Frozen artefacts (rules, prompts, predictions, "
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
