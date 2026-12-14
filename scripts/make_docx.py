# -*- coding: utf-8 -*-
"""Render the manuscript markdown into a NEJM-styled Word document.

Usage:
    python scripts/make_docx.py en
    python scripts/make_docx.py zh

Layout rules (NEJM standard):
  * A4; 2.54 cm margins all round; page number at the top right of every page.
  * Body: Times New Roman 12 pt (SimSun for Chinese), double-spaced, ragged right,
    first-line indent; section headings 12 pt bold, title 15 pt bold.
  * One table per page in its own section (landscape only when the table needs it);
    three-line tables: top/bottom rules, a rule under the header, no vertical rules
    and no shading; header row repeated, rows not split across pages.
  * One figure per page with its legend below; legends 11 pt.
  * Structured abstract with bold run-in labels; references double-spaced, hanging indent.
"""
from __future__ import annotations

import os
import re
import sys
from datetime import date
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

# Figure numbers are assigned by first citation, not by the historical file
# stem.  The stems are content-named and were not renamed (see
# outputs/paper/figure_legends.md).  Both language versions use the English
# submission order (4 arbiter / 5 performance): the Chinese §3.1 figure
# parenthetical was removed so the ZH first-citation order matches EN.
# Keeping the mapping here is the single render-time source of truth; do not
# reorder by the number in a stem.
FIGURE_STEMS = {
    "en": {
        1: "figure1_architecture",
        2: "figure6_worked_example",
        3: "figure4_evaluation_design",
        4: "figure3_arbiter_behaviour",
        5: "figure2_performance",
        6: "figure5_failure_modes",
    },
    "zh": {
        1: "figure1_architecture",
        2: "figure6_worked_example",
        3: "figure4_evaluation_design",
        4: "figure3_arbiter_behaviour",
        5: "figure2_performance",
        6: "figure5_failure_modes",
    },
}

# R1-05: shared word-count definition (also imported by build_submission_pkg_local.py).
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))
import text_limits  # noqa: E402  (project module, path set above)

LANG = sys.argv[1] if len(sys.argv) > 1 else "en"
FIGURES = {n: FIG / f"{stem}.png"
           for n, stem in FIGURE_STEMS.get(LANG, FIGURE_STEMS["en"]).items()}
if LANG == "zh":
    SRC = P / "manuscript.md"
    OUT = P / "manuscript_cn_formatted.docx"
    BODY_FONT, BODY_EA = "Times New Roman", "宋体"
    HEAD_EA = "黑体"
    FIRST_INDENT = Cm(0.85)
    _cn_title_line = SRC.read_text(encoding="utf-8").split("\n", 1)[0]
    TITLE = _cn_title_line.lstrip("# ").strip()
    SUBTITLE = f"中文稿 · {date.today().isoformat()}（修回稿）"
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
SUP_RE = re.compile(r"\^\[([0-9,\u2013\-]+)\]")  # Lancet-style citation marker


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

# landscape text width = 29.7 - 2*1.6 ; portrait = 21 - 3.0 - 2.5
W_LAND, W_PORT = 26.5, 15.9   # landscape = 29.7 - 2*1.6 ; portrait = 21 - 2*2.54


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


def add_runs(par, text, size=12, base_bold=False, ea=None, mono_ok=True,
             base_italic=False):
    """Split **bold**, *italic*, `code` and ^[n] citation markers into runs.

    ^[...] carries the reference numbers: Lancet style puts them in superscript.
    """
    pos = 0
    for m in SUP_RE.finditer(text):
        if m.start() > pos:
            _add_md_runs(par, text[pos:m.start()], size, base_bold, ea, mono_ok, base_italic)
        run = par.add_run(m.group(1))
        set_run_font(run, size=size, bold=base_bold, italic=base_italic, ea=ea)
        run.font.superscript = True
        pos = m.end()
    if pos < len(text):
        _add_md_runs(par, text[pos:], size, base_bold, ea, mono_ok, base_italic)


def _add_md_runs(par, text, size, base_bold, ea, mono_ok, base_italic):
    parts = re.split(r"(\*\*.+?\*\*|`[^`]+`|\*[^*\n]+?\*)", text)
    for part in parts:
        if not part:
            continue
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            add_runs(par, part[2:-2], size, True, ea, mono_ok, base_italic)
            continue
        if part.startswith("*") and part.endswith("*") and len(part) > 2:
            add_runs(par, part[1:-1], size, base_bold, ea, mono_ok, True)
            continue
        mono = part.startswith("`") and part.endswith("`") and len(part) > 2
        if mono:
            part = part[1:-1]
            mono = mono_ok
        run = par.add_run(part)
        set_run_font(run, size=size - 0.5 if mono else size, bold=base_bold,
                     italic=base_italic, ea=ea)
        if mono:
            rPr = run._element.get_or_add_rPr()
            rFonts = rPr.find(qn("w:rFonts"))
            if rFonts is None:
                rFonts = OxmlElement("w:rFonts")
                rPr.append(rFonts)
            rFonts.set(qn("w:ascii"), "Consolas")
            rFonts.set(qn("w:hAnsi"), "Consolas")


def para(doc, text="", size=12, align=WD_ALIGN_PARAGRAPH.LEFT, indent=True,
         space_before=0, space_after=0, bold=False, ea=None, keep_next=False,
         page_break=False, line=None):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = align
    # NEJM manuscript style: 12 pt Times, double-spaced body, ragged right;
    # tables, notes and legends keep single-ish spacing.
    pf.line_spacing = line if line is not None else (2.0 if size >= 11 else 1.2)
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.first_line_indent = FIRST_INDENT if indent else None
    pf.keep_with_next = keep_next
    pf.page_break_before = page_break
    if text:
        add_runs(p, text, size=size, base_bold=bold, ea=ea)
    return p


def heading(doc, text, level=1, page_break=False):
    size = 13 if level == 1 else 12
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(12 if level == 1 else 8)
    pf.space_after = Pt(4)
    pf.line_spacing = 1.15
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


# Column widths. The first claim on the width is every column's longest unbreakable token,
# header included: a rule_id such as "caffeine_iop_monitoring" or the word "medium" must not be
# split mid-word. Tokens longer than MAX_TOKEN_CM (URLs, DOIs) are allowed to break, as they
# always were. On top of the minimum each column has a wanted width from its mean cell length;
# spare width scales every column up in proportion, a shortfall is shared between minimum and
# wanted. A wide table (Tables 2 and 4 carry columns restored on 2026-12-09) steps down to
# 8.5 pt or 8 pt when the tokens alone would leave less than about a fifth of the width.
try:
    from PIL import ImageFont
    _ARIAL = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 100)
except Exception:  # no PIL or no Arial: fall back to a rough per-character estimate
    _ARIAL = None

CELL_PAD_CM = 0.30   # both cell margins (0.10 cm each, see add_table) plus a little slack
MAX_TOKEN_CM = 5.2   # tokens wider than this (URLs, DOIs) break, as they always did
MIN_FREE_SHARE = 0.2  # step the font down unless this share of the width is left for the text


def text_cm(s, pt):
    s = re.sub(r"[*`]", "", str(s))
    if _ARIAL is not None:
        return _ARIAL.getlength(s) / 100 * pt / 72 * 2.54
    return len(s) * 0.56 * pt / 72 * 2.54


def table_layout(rows, total_cm):
    """Return (font size in pt, column widths in cm) for one table."""
    n = max(len(r) for r in rows)

    def measure(pt):
        mins, wants = [], []
        for i in range(n):
            col = [str(r[i]) if i < len(r) else "" for r in rows]
            # Word and LibreOffice both break after a hyphen or dash, so those end a token too;
            # an underscore does not, which is why rule_ids have to fit whole.
            longest = min(MAX_TOKEN_CM, max((text_cm(t, pt) for c in col for t in re.split(r"[\s\-\u2013\u2014]+", c)),
                                            default=0.0))
            mean = sum(len(c) for c in col) / len(col)  # header included: it sets a floor for the column
            want = max(longest, min(0.45 * total_cm, text_cm("x" * min(45, max(14, int(mean))), pt)))
            mins.append(longest + CELL_PAD_CM)
            wants.append(want + CELL_PAD_CM)
        return mins, wants

    for pt in (9, 8.5, 8):
        mins, wants = measure(pt)
        if sum(mins) <= (1.0 - MIN_FREE_SHARE) * total_cm:
            break
    smin, swant = sum(mins), sum(wants)
    if smin >= total_cm:   # still too wide at the smallest font: shrink the minimums
        return pt, [m * total_cm / smin for m in mins]
    if swant <= total_cm:  # room to spare: every column grows in proportion
        return pt, [w * total_cm / swant for w in wants]
    room, pool = total_cm - smin, swant - smin
    return pt, [m + room * (w - m) / pool for m, w in zip(mins, wants)]


def table_rule(tag, sz):
    el = OxmlElement(f"w:{tag}")
    el.set(qn("w:val"), "single")
    el.set(qn("w:sz"), str(sz))
    el.set(qn("w:space"), "0")
    el.set(qn("w:color"), "000000")
    return el


def add_table(doc, rows, total_cm):
    header, body = rows[0], rows[1:]
    ncols = max(len(r) for r in rows)
    table = doc.add_table(rows=1, cols=ncols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    tblPr = table._tbl.tblPr
    # NEJM rules: a rule above the header, one below it, one at the foot; no vertical or inner rules.
    borders = OxmlElement("w:tblBorders")
    for tag in ("top", "left", "bottom", "right", "insideH", "insideV"):
        if tag in ("top", "bottom"):
            borders.append(table_rule(tag, 12))
        else:
            el = OxmlElement(f"w:{tag}")
            el.set(qn("w:val"), "nil")
            borders.append(el)
    tblPr.append(borders)
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)
    # Narrow cell margins: with them the eight-column Table 2 keeps room for its text columns.
    mar = OxmlElement("w:tblCellMar")
    for side in ("left", "right"):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:w"), "57")  # 0.10 cm
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tblPr.append(mar)
    font_pt, widths = table_layout(rows, total_cm)
    for i, w in enumerate(widths):
        table.columns[i].width = Cm(w)

    hdr = table.rows[0]
    trPr = hdr._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    trPr.append(OxmlElement("w:cantSplit"))
    for i in range(ncols):
        cell = hdr.cells[i]
        cell.width = Cm(widths[i])
        cell.text = ""
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 0.95
        add_runs(p, header[i] if i < len(header) else "", size=font_pt, base_bold=True, mono_ok=False)
        tcPr = cell._tc.get_or_add_tcPr()
        head_rule = OxmlElement("w:tcBorders")
        head_rule.append(table_rule("bottom", 6))
        tcPr.append(head_rule)
    for row in body:
        cells = table.add_row().cells
        table.rows[-1]._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for i in range(ncols):
            cell = cells[i]
            cell.width = Cm(widths[i])
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 0.95
            val = row[i] if i < len(row) else ""
            add_runs(p, val if str(val).strip() else "—", size=font_pt, mono_ok=False)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return table


def needs_landscape(rows):
    """Portrait unless the table has six or more columns or its words alone need the wide page."""
    ncols = max(len(r) for r in rows)
    if ncols >= 6:
        return True
    mins = 0.0
    for i in range(ncols):
        col = [str(r[i]) if i < len(r) else "" for r in rows]
        longest = min(MAX_TOKEN_CM, max((text_cm(t, 9) for c in col
                                         for t in re.split(r"[\s\-\u2013\u2014]+", c)), default=0.0))
        mins += longest + CELL_PAD_CM
    return mins > 0.92 * W_PORT


def add_page_number(section):
    """NEJM style: the page number sits at the top right of every page."""
    section.header.is_linked_to_previous = False
    p = section.header.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.space_after = Pt(0)
    label = p.add_run("Page ")
    set_run_font(label, size=9)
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


def figure_section(doc, img):
    """Start a page for one figure: landscape for wide figures, portrait otherwise."""
    w_px, h_px = Image.open(img).size
    land = (w_px / h_px) > 1.9
    ns = doc.add_section(WD_SECTION.NEW_PAGE)
    ns.orientation = WD_ORIENT.LANDSCAPE if land else WD_ORIENT.PORTRAIT
    ns.page_width, ns.page_height = (Cm(29.7), Cm(21)) if land else (Cm(21), Cm(29.7))
    ns.top_margin = ns.bottom_margin = Cm(2.0)
    ns.left_margin = ns.right_margin = Cm(1.6) if land else Cm(1.5)
    if not land:
        ns.left_margin = ns.right_margin = Cm(1.5)
    add_page_number(ns)
    return land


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
    joined = join_lines(buf)
    # On the title page each numbered affiliation keeps its own line.
    if not any(k == "h1" for k, _ in blocks) and re.match(r"^\d\s", buf[0]):
        joined = "\n".join(buf)
    blocks.append(("p", joined))

# ---------------------------------------------------------------- tables
# Five file-backed tables, rendered once in number order under a single "Tables"
# heading at the end of the document; references in the running text stay in place.
# Numbers follow first citation.  Stems are content-named and were not renamed:
# table6_performance.md is Table 4 (component ablation merged with performance by
# layer) and table7_failure_root_cause.md is Table 5.  TABLE_NUMBER is the single
# mapping used to render each file under its canonical number.
TABLE_NUMBER = {
    "table1_registry.md": 1,
    "table2_rules.md": 2,
    "table3_validation.md": 3,
    "table6_performance.md": 4,
    "table7_failure_root_cause.md": 5,
}
TABLE_FILES = [
    "table1_registry.md", "table2_rules.md", "table3_validation.md",
    "table6_performance.md", "table7_failure_root_cause.md",
]
TABLE_ZH = {
    "table1_registry.md": "表 1. 注册表覆盖",
    "table2_rules.md": "表 2. 规则目录（16 条规则）——渲染节选（11 列中的 8 列）",
    "table3_validation.md": "表 3. 各评估层：例数、参考来源与可支持的结论",
    "table6_performance.md": "表 4. 各配置 × 评估层性能（记录级，五轮）",
    "table7_failure_root_cause.md": "表 5. 全部 case 级不一致条目的失败根因",
}
# R1-06: the Chinese build keeps the English table bodies (column names and cells)
# but must not inherit the English notes.  Each body is explicitly marked
# English-only, and every note — the key caveats live there — is rendered from a
# Chinese translation.  The translations sit beside the tables instead of a second
# copy of the numeric cells, so a table revision has one body to maintain.
TABLE_NOTES_ZH_DIR = ROOT / "outputs/tables/zh_notes"
TABLE_EN_ONLY_MARK = "表体为英文（English-only）；表注为中文译文。"


def zh_table_notes(fn: str) -> list[str]:
    path = TABLE_NOTES_ZH_DIR / fn
    if not path.exists():
        raise SystemExit(
            f"[make_docx] missing Chinese table notes for {fn}: {path}; "
            "the Chinese build must not fall back to the English notes"
        )
    paras, buf = [], []
    for line in path.read_text(encoding="utf-8").splitlines() + [""]:
        if line.strip():
            buf.append(line.strip())
        elif buf:
            paras.append(join_lines(buf))
            buf = []
    return [TABLE_EN_ONLY_MARK] + paras

TRIM = {
    # The rule catalogue has 11 columns in outputs/tables/table2_rules.md; this
    # 8-column whitelist is a deliberate width trim.  The three dropped columns
    # (risk_type, entity_a_flags, entity_b_flags) are declared as an excerpt in that
    # table's own note, which names where the full field set is delivered.  Every
    # other table is rendered with all of its columns.
    "table2_rules.md": ["rule_id", "severity", "interaction_class", "evidence_directness",
                       "route_basis", "patient_factors", "escalation_map", "citation_count"],
}


def trim_rows(fn, rows):
    cols = TRIM.get(fn)
    if not cols:
        return rows
    hdr = rows[0]
    idx = [hdr.index(c) for c in cols if c in hdr]
    out = [[r[i] if i < len(r) else "" for i in idx] for r in rows]
    if fn.startswith("table2"):
        # escalation_map carries the rule file's dict literal; print it as a mapping.
        for r in out[1:]:
            for j, v in enumerate(r):
                r[j] = re.sub(r"`?\{'([a-z_0-9]+)': '([a-z]+)'}`?", r"`\1` → \2", v)
    return out


table_blocks = []
for fn in TABLE_FILES:
    path = ROOT / "outputs/tables" / fn
    if not path.exists():
        continue
    raw_lines = path.read_text(encoding="utf-8").splitlines()
    tlines = [l.rstrip() for l in raw_lines if l.strip()]
    title = TABLE_ZH.get(fn, tlines[0].lstrip("# ").strip()) if LANG == "zh" else tlines[0].lstrip("# ").strip()
    _expected = TABLE_NUMBER[fn]
    _m = re.match(r"^(?:Table|表)\s*(\d+)\.", title)
    if not _m or int(_m.group(1)) != _expected:
        raise SystemExit(
            f"[make_docx] {fn} renders as '{title}', but the canonical table number is "
            f"{_expected}; fix the file heading or TABLE_NUMBER before building"
        )
    rows = []
    t_end = -1
    for k, l in enumerate(raw_lines):
        if l.lstrip().startswith("|"):
            t_end = k
            raw = l.strip().strip("|")
            cells = [c.strip() for c in raw.split("|")]
            if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                rows.append(cells)
    if not rows:
        continue
    # 表下脚注必须进 Word：† ‡ 标注说明、by construction、30 = 29 + 1 都写在脚注里。
    # 空行分段，段内换行接空格；"- " 列表项排版成短横。
    note_paras, buf = [], []
    for l in raw_lines[t_end + 1:] + [""]:
        if l.strip():
            buf.append(l.strip())
        elif buf:
            note_paras.append(" ".join(buf))
            buf = []
    if LANG == "zh":
        note_paras = zh_table_notes(fn)
    trimmed = trim_rows(fn, rows)
    table_blocks.append({"num": TABLE_NUMBER[fn], "title": title,
                         "rows": trimmed, "notes": note_paras})

table_blocks.sort(key=lambda t: t["num"])
seen = [t["num"] for t in table_blocks]
if seen != [1, 2, 3, 4, 5]:
    raise SystemExit(f"[make_docx] table order is {seen}, expected 1-5; fix TABLE_FILES")

# CHANGELOG AA13: documents must not carry a version label. Check every rendered
# block (running text, captions, table titles and notes) before writing the docx.
_V2 = re.compile(r"(?<![A-Za-z0-9])v2\.\d", re.IGNORECASE)


def _reject_v2(text: str, where: str) -> None:
    for m in _V2.finditer(text):
        # AA13 forbids *document version labels*, not artefact names. The delivered
        # release tree is literally `outputs/release/mingmu-release-v2.4/`, cited in
        # the data-availability statement; exempt version-like tokens that are a
        # path segment ending in "/", and keep rejecting labels such as "v2.4 re-run".
        before = text[m.start() - 1] if m.start() else ""
        if before in "-_/" and text[m.end():m.end() + 1] == "/":
            continue
        raise SystemExit(
            f"[make_docx] forbidden version label '{m.group(0)}' in {where}; "
            "CHANGELOG AA13 requires no v2.x in the rendered document"
        )


for kind, payload in blocks:
    if kind in ("p", "tnote", "h1", "h2", "ref"):
        _reject_v2(str(payload), f"running text ({kind})")
    elif kind == "table":
        _reject_v2(" ".join(" ".join(str(c) for c in row) for row in payload), "inline table")
for t in table_blocks:
    _reject_v2(t["title"], "table title")
    _reject_v2(" ".join(" ".join(str(c) for c in row) for row in t["rows"]), f"table {t['num']} cells")
    _reject_v2(" ".join(t["notes"]), f"table {t['num']} notes")

idx = next((k for k, (kind, payload) in enumerate(blocks)
            if kind == "h1" and payload.startswith(L_APPX)), len(blocks))
blocks[idx:idx] = [("h1", L_TABLES)] + [("ttable", t) for t in table_blocks]

# ---------------------------------------------------------------- build
doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.top_margin, sec.bottom_margin = Cm(2.54), Cm(2.54)
sec.left_margin, sec.right_margin = Cm(2.54), Cm(2.54)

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
set_run_font(run, size=15, bold=True, ea=HEAD_EA)

p = doc.add_paragraph()
p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(14)
run = p.add_run(SUBTITLE)
set_run_font(run, size=10, italic=True)
run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

pending_fig = None
first_fig = True
tables_heading_pending = False
title_words_done = False
title_page_open = True
appendix_open = False

WORD_LABELS = ("Background:", "Methods:", "Results:", "Conclusions:", "背景：", "方法：", "结果：", "结论：")


def para_structured(doc, text):
    """Structured abstract: the run-in labels in bold, NEJM style."""
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf.line_spacing = 2.0
    pf.space_after = Pt(0)
    pf.first_line_indent = None
    for piece in re.split("(" + "|".join(re.escape(x) for x in WORD_LABELS) + ")", text):
        if not piece:
            continue
        add_runs(p, piece, size=12, base_bold=piece in WORD_LABELS)
    return p


def word_counts():
    """The title page carries the two word counts, as in an NEJM manuscript."""
    t = SRC.read_text(encoding="utf-8")

    def between(a, b):
        i = t.find(a)
        j = t.find(b, i + len(a)) if i >= 0 else -1
        return t[i + len(a):j] if i >= 0 and j > i else ""

    def body_table_count(s: str) -> int:
        """Count markdown tables in the running text (numbered table sections excluded).

        BUILD-05: the title page used to hardcode "6 tables", which silently dropped
        the two unnumbered body tables rendered from the manuscript. Count what the
        document actually contains instead, so numbering or moving those tables is
        reflected without editing this script.
        """
        n, prev = 0, False
        for line in s.splitlines():
            row = line.lstrip().startswith("|")
            if row and not prev:
                n += 1
            prev = row
        return n

    if LANG == "zh":
        ab = between("## 摘要", "## 1. 引言")
        # R1-05: same definition as the English build and the submission checklist —
        # main text runs from the Introduction to the last body section (结论), and the
        # count stops at the first back-matter heading (伦理声明).
        main = between("## 1. 引言", "## 伦理声明")
        n = lambda s: len(re.findall(r"[\u4e00-\u9fff]", s))
        ab = "\n".join(l for l in ab.splitlines() if not l.strip().startswith("**关键词"))
        n_tables = len(table_blocks)  # five file-backed tables
        line = f"字数（摘要）：{n(ab):,} 字；字数（正文）：{n(main):,} 字；表 {n_tables} 张；图 {len(FIGURES)} 幅。"
    else:
        # R1-05: one definition for both artefacts — 1. Introduction through the body
        # (Conclusions included), whitespace tokeniser.  scripts/text_limits.py owns the
        # markers and the tokeniser; the submission checklist imports the same functions.
        ab_words = text_limits.abstract_words(t)
        main_words = text_limits.main_text_words(t)
        n_tables = len(table_blocks)  # five file-backed tables
        line = (f"Word count (abstract): {ab_words:,}; word count (main text): "
                f"{main_words:,}; {n_tables} tables; {len(FIGURES)} figures.")
    p = doc.add_paragraph()
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(10)
    p.paragraph_format.line_spacing = 1.15
    run = p.add_run(line)
    set_run_font(run, size=10, italic=True)


in_mapping = False
for kind, payload in blocks:
    if in_mapping:
        if kind in ("p", "table", "tnote", "sep"):
            continue
        if kind in ("h1", "h2"):
            in_mapping = False
    if kind == "p" and re.match(r"^(Figure files?|图文件)\s*[:：]", str(payload)):
        # BUILD-04: production note (figure -> file stem), not manuscript content.
        continue
    if kind == "h1":
        if re.match(r"^(Figure number to file mapping|图号)", str(payload)):
            # Production note (figure number -> file stem): kept in the markdown,
            # not part of the manuscript, so it is not rendered.
            in_mapping = True
            continue
        if payload.startswith(L_APPX):
            # The citation appendix is a wide five-column table: give the heading and
            # the table the same landscape page and let the table flow across pages.
            ns = doc.add_section(WD_SECTION.NEW_PAGE)
            ns.orientation = WD_ORIENT.LANDSCAPE
            ns.page_width, ns.page_height = Cm(29.7), Cm(21)
            ns.top_margin = ns.bottom_margin = Cm(2.0)
            ns.left_margin = ns.right_margin = Cm(1.6)
            add_page_number(ns)
            appendix_open = True
        if payload.startswith(L_FIGS):
            # Figures get their own section; wide figures go landscape so each fills
            # more of its page without shrinking the legend.
            figure_section(doc, FIGURES[1])
        if payload in ("Abstract", "摘要"):
            if not title_words_done:
                title_words_done = True
                word_counts()
            heading(doc, payload, 1, page_break=True)
            title_page_open = False
        elif payload in ("References", "参考文献", L_TABLES):
            if payload == L_TABLES:
                # D19: the "Tables" heading shares the first table's page; rendering
                # it in its own section leaves a page carrying only the heading.
                tables_heading_pending = True
                continue
            ns = doc.add_section(WD_SECTION.NEW_PAGE)
            ns.orientation = WD_ORIENT.PORTRAIT
            ns.page_width, ns.page_height = Cm(21), Cm(29.7)
            ns.top_margin = ns.bottom_margin = Cm(2.54)
            ns.left_margin, ns.right_margin = Cm(2.54), Cm(2.54)
            add_page_number(ns)
            heading(doc, payload, 1)
        else:
            heading(doc, payload, 1)
        if payload.startswith(L_FIGS):
            pending_fig = "legends"
    elif kind == "h2":
        heading(doc, payload, 2)
    elif kind == "sep":
        continue
    elif kind == "ttable":
        rows = payload["rows"]
        landscape = needs_landscape(rows)
        ns = doc.add_section(WD_SECTION.NEW_PAGE)
        ns.orientation = WD_ORIENT.LANDSCAPE if landscape else WD_ORIENT.PORTRAIT
        ns.page_width, ns.page_height = (Cm(29.7), Cm(21)) if landscape else (Cm(21), Cm(29.7))
        if landscape:
            ns.top_margin = ns.bottom_margin = Cm(2.0)
            ns.left_margin = ns.right_margin = Cm(1.6)
        else:
            ns.top_margin = ns.bottom_margin = Cm(2.54)
            ns.left_margin, ns.right_margin = Cm(2.54), Cm(2.54)
        add_page_number(ns)
        if tables_heading_pending:
            heading(doc, L_TABLES, 1)
            tables_heading_pending = False
        heading(doc, payload["title"], 2)
        add_table(doc, rows, W_LAND if landscape else W_PORT)
        for nline in payload["notes"]:
            if nline.startswith("- "):
                nline = "– " + nline[2:]
            para(doc, nline, size=8, indent=False, space_after=2, line=1.0)
    elif kind == "table":
        if payload:
            add_table(doc, payload, W_LAND if appendix_open else W_PORT)
    elif kind == "tnote":
        for nline in payload:
            if nline.startswith("- "):
                nline = "– " + nline[2:]
            para(doc, nline, size=8, indent=False, space_after=2, line=1.0)
    elif kind == "ref":
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.line_spacing = 2.0
        pf.space_after = Pt(0)
        pf.left_indent = Cm(0.85)
        pf.first_line_indent = Cm(-0.85)
        pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
        add_runs(p, payload, size=11.5)
    elif kind == "p":
        text = payload
        if title_page_open:
            # Title page: byline centred, affiliations and identifiers in small type,
            # as on the first page of an NEJM manuscript.
            t = text.strip()
            if re.match(r"^(?:\d\s|ORCID|\*)", t):
                # The affiliation block arrives as one text with line breaks; keep
                # each affiliation its own paragraph so revision marks stay faithful.
                for line in t.splitlines():
                    if line.strip():
                        para(doc, line.strip(), size=9.5, indent=False,
                             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
            else:
                para(doc, text, size=12, indent=False, align=WD_ALIGN_PARAGRAPH.CENTER,
                     space_after=12)
            continue
        if pending_fig == "legends":
            m = re.match(r"^(?:Figure|图)\s*(\d)\.", text.lstrip("*").strip())
            if m:
                n = int(m.group(1))
                img = FIGURES.get(n)
                if img and img.exists():
                    w_px, h_px = Image.open(img).size
                    land = figure_section(doc, img) if not first_fig else (w_px / h_px > 1.9)
                    max_w, max_h = (25.7, 15.0) if land else (18.0, 15.5)
                    if img.name == "figure6_worked_example.png":
                        max_w, max_h = 18.0, 20.6
                    width = min(max_w, max_h * w_px / h_px)
                    pic = doc.add_paragraph()
                    pic.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    pic.paragraph_format.space_before = Pt(0)
                    pic.paragraph_format.space_after = Pt(8)
                    pic.paragraph_format.keep_with_next = True
                    first_fig = False
                    pic.add_run().add_picture(str(img), width=Cm(width))
            para(doc, text, size=10.5, indent=False, space_after=4, line=1.15)
        elif text.startswith("**Keywords") or text.startswith("**关键词"):
            para(doc, text, indent=False)
        elif re.match(r"^\[\d+\]", text):
            p = doc.add_paragraph()
            pf = p.paragraph_format
            pf.line_spacing = 2.0
            pf.space_after = Pt(0)
            pf.left_indent = Cm(0.85)
            pf.first_line_indent = Cm(-0.85)
            pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
            add_runs(p, text, size=11.5)
        elif re.match(r"^\**?(Background:|背景：)", text):
            para_structured(doc, text)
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

# 原子替换：先写同目录临时文件再 os.replace，避免 Word/WPS 占用或杀软扫描带来的
# OSError [Errno 22]（BUILD-ERR-02）。同目录保证 os.replace 在同一卷上是原子操作。
# BUILD-ERROR-01: WPS/Word 可能短暂持有目标文件的句柄（WinError 5/32）。临时文件名
# 带时间戳和 pid 以免上一次崩溃留下的 .tmp 被复用；替换失败时退避重试，仍失败则把
# 成品写到带时间戳的旁路文件并明确报错，绝不静默丢弃重建结果。
import time

tmp = OUT.with_name(f"{OUT.stem}.{os.getpid()}.{int(time.time() * 1000)}.tmp.docx")
try:
    doc.save(tmp)
    last_err = None
    for attempt in range(8):
        try:
            os.replace(tmp, OUT)
            last_err = None
            break
        except PermissionError as exc:  # WinError 5 / 32: target held by WPS or a reader
            last_err = exc
            time.sleep(0.75 * (attempt + 1))
    if last_err is not None:
        fallback = OUT.with_name(f"{OUT.stem}.rebuild-{int(time.time())}.docx")
        os.replace(tmp, fallback)
        raise PermissionError(
            f"could not replace locked {OUT.name}; rebuilt copy saved as {fallback.name}")
except Exception:
    try:
        tmp.unlink()
    except OSError:
        pass
    raise
print(f"[docx] {OUT}  ({OUT.stat().st_size/1024:.0f} KB)")
