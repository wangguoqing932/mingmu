#!/usr/bin/env python
"""make_tracked_changes.py - build a Word file containing real tracked changes.

Turns two .docx files (OLD = what the reviewers read, NEW = the revision) into one
.docx that carries native Word revision marks (w:ins / w:del). The NEW document is
used as the base, so its styles, sections, page setup, figures and tables are kept
exactly; revision marks are added relative to OLD.

Usage:
    python -X utf8 scripts/make_tracked_changes.py <old.docx> <new.docx> <out.docx>
    python -X utf8 scripts/make_tracked_changes.py          # uses the defaults below

Design notes
------------
* Body is walked in document order; top-level paragraphs and tables are "blocks".
* Block sequences are aligned with difflib.SequenceMatcher on whitespace-normalised
  text. Tables get a structural key (row count + first cell) so matching tables
  align as equal and are then compared cell-by-cell (word-level diff per cell).
* Figure-only paragraphs and mid-document section-break paragraphs are anchor
  blocks ("\x00DRAW\x00n" / "\x00SECT\x00n") so they pair up in order and are never
  rewritten.
* Word-level diffs rebuild the affected paragraph's runs: unchanged words as plain
  runs, removed words inside w:del with w:delText, added words inside w:ins. Run
  formatting (w:rPr) is deep-copied from the run each token came from.
* Runs containing w:drawing / w:fldChar / w:instrText are never wrapped, and
  paragraphs whose pPr holds a section break are never touched: such content cannot
  be represented as a revision mark safely.
* Every generated w:ins / w:del carries a unique integer w:id, author "Mingmu
  authors" and date 2026-12-08T00:00:00Z. Deleted text always uses w:delText.
* Content deep-copied from OLD must not reference relationships (images,
  hyperlinks); such blocks are skipped defensively rather than corrupting the
  output.

Known systematic difference left as-is: citations changed from numbered "[12]" to
Harvard "(Author, year)" and the reference list was reformatted - these appear as
ordinary large word-level revisions.
"""

from __future__ import annotations

import copy
import difflib
import re
import sys
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"

AUTHOR = "Mingmu revision"
DATE = "2026-12-10T00:00:00Z"
REV_ID_BASE = 1000

_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OLD = _ROOT / "outputs" / "paper" / "manuscript_en_polished.docx"
DEFAULT_NEW = _ROOT / "outputs" / "paper" / "manuscript_en_formatted.docx"
DEFAULT_OUT = _ROOT / "outputs" / "paper" / "manuscript_en_tracked_changes.docx"


# --------------------------------------------------------------------------
# small text / run helpers
# --------------------------------------------------------------------------

def norm_text(s: str) -> str:
    return " ".join(s.split())


_TOKEN_RE = re.compile(r"\s*\S+|\s+")


def tokenize(text: str):
    """Split into word tokens with their LEADING whitespace attached, plus any
    stray trailing whitespace. Leading-attachment keeps the separator together
    with the word that follows, so deleted/inserted spans keep the space that
    separates them from the unchanged text before them."""
    return _TOKEN_RE.findall(text)


def token_key(tok: str) -> str:
    return " ".join(tok.split())


def run_text(r_el) -> str:
    parts = []
    for node in r_el.iter():
        if node.tag in (W + "t", W + "delText"):
            parts.append(node.text or "")
        elif node.tag == W + "tab":
            parts.append("\t")
        elif node.tag in (W + "br", W + "cr"):
            parts.append("\n")
    return "".join(parts)


def para_text(p_el) -> str:
    """Text of the direct runs of a paragraph (no hyperlink/field content here)."""
    return "".join(run_text(r) for r in p_el.findall(W + "r"))


def unsafe_reason(el):
    """Revision marks must not wrap drawings, fields or instruction text."""
    for tag in ("drawing", "fldChar", "instrText"):
        if el.find(".//" + W + tag) is not None:
            return tag
    return None


def para_is_section_break(p_el) -> bool:
    return p_el.find(W + "pPr/" + W + "sectPr") is not None


def has_external_refs(el) -> bool:
    """True if the subtree references relationships (images, hyperlinks, ...)."""
    return any(attr.startswith(R) for node in el.iter() for attr in node.attrib)


def para_model(p_el) -> dict:
    """Token stream of a paragraph plus, per token, the run it came from."""
    runs = [r for r in p_el.findall(W + "r") if r.getparent() is p_el]
    tokens, srcs = [], []
    for ri, r in enumerate(runs):
        for tok in tokenize(run_text(r)):
            tokens.append(tok)
            srcs.append(ri)
    return {"tokens": tokens, "srcs": srcs, "runs": runs}


# --------------------------------------------------------------------------
# revision element builders
# --------------------------------------------------------------------------

class RevFactory:
    def __init__(self):
        self._n = REV_ID_BASE

    def element(self, kind: str):
        self._n += 1
        el = OxmlElement("w:" + kind)
        el.set(W + "id", str(self._n))
        el.set(W + "author", AUTHOR)
        el.set(W + "date", DATE)
        return el

    @property
    def count(self) -> int:
        return self._n - REV_ID_BASE


def make_run(src_run, text: str, text_tag: str):
    """A w:r with the source run's formatting; text goes into w:t or w:delText."""
    r = OxmlElement("w:r")
    rpr = src_run.find(W + "rPr")
    if rpr is not None:
        r.append(copy.deepcopy(rpr))
    t = OxmlElement("w:" + text_tag)
    t.text = text
    if text != text.strip():
        t.set(qn("xml:space"), "preserve")
    r.append(t)
    return r


def emit_runs(parent, model, lo, hi, text_tag):
    """Emit tokens [lo, hi) of a model as runs, grouping tokens by source run."""
    i = lo
    while i < hi:
        j = i
        while j + 1 < hi and model["srcs"][j + 1] == model["srcs"][i]:
            j += 1
        parent.append(make_run(model["runs"][model["srcs"][i]],
                               "".join(model["tokens"][i:j + 1]), text_tag))
        i = j + 1


def word_diff(old_m, new_m):
    a = [token_key(t) for t in old_m["tokens"]]
    b = [token_key(t) for t in new_m["tokens"]]
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    return sm.get_opcodes()


def emit_equal_region(p_el, old_m, new_m, i1, i2, j1, j2, rev):
    """Emit an equal opcode range token by token. Tokens whose raw text is
    identical come out as plain runs; tokens matched only up to whitespace
    (e.g. run-boundary spacing that differs between OLD and NEW) become explicit
    micro del+ins pairs, so that accepting or rejecting the changes both
    reconstruct the exact source text."""
    n = i2 - i1
    k = 0
    while k < n:
        if old_m["tokens"][i1 + k] == new_m["tokens"][j1 + k]:
            start = k
            while k < n and old_m["tokens"][i1 + k] == new_m["tokens"][j1 + k]:
                k += 1
            emit_runs(p_el, new_m, j1 + start, j1 + k, "t")
        else:
            start = k
            while k < n and old_m["tokens"][i1 + k] != new_m["tokens"][j1 + k]:
                k += 1
            dele = rev.element("del")
            p_el.append(dele)
            emit_runs(dele, old_m, i1 + start, i1 + k, "delText")
            ins = rev.element("ins")
            p_el.append(ins)
            emit_runs(ins, new_m, j1 + start, j1 + k, "t")


def rebuild_para_content(p_el, old_p, new_p, rev):
    """Replace paragraph content with a word-level diff of old text -> new text."""
    old_m, new_m = para_model(old_p), para_model(new_p)
    for child in list(p_el):
        if child.tag != W + "pPr":
            p_el.remove(child)
    for tag, i1, i2, j1, j2 in word_diff(old_m, new_m):
        if tag == "equal":
            emit_equal_region(p_el, old_m, new_m, i1, i2, j1, j2, rev)
        elif tag in ("insert", "replace"):
            if tag == "replace":
                dele = rev.element("del")
                p_el.append(dele)
                emit_runs(dele, old_m, i1, i2, "delText")
            ins = rev.element("ins")
            p_el.append(ins)
            emit_runs(ins, new_m, j1, j2, "t")
        else:  # delete
            dele = rev.element("del")
            p_el.append(dele)
            emit_runs(dele, old_m, i1, i2, "delText")


def mark_paragraph_mark(p_el, rev, kind):
    """Mark the paragraph mark itself inserted/deleted (w:ins/w:del in pPr/rPr)."""
    ppr = p_el.find(W + "pPr")
    if ppr is None:
        ppr = OxmlElement("w:pPr")
        p_el.insert(0, ppr)
    rpr = ppr.find(W + "rPr")
    if rpr is None:
        rpr = OxmlElement("w:rPr")
        sectpr = ppr.find(W + "sectPr")
        if sectpr is not None:          # CT_PPr: rPr must precede sectPr
            ppr.insert(list(ppr).index(sectpr), rpr)
        else:
            ppr.append(rpr)
    rpr.insert(0, rev.element(kind))    # CT_ParaRPr: ins/del come first


def wrap_runs(p_el, rev, kind):
    """Wrap the paragraph's runs in w:ins/w:del groups; for w:del also convert the
    wrapped runs' w:t elements to w:delText. Runs containing drawings/fields are
    left untouched. Returns True if anything was wrapped."""
    wrapped = False
    group = []

    def flush():
        nonlocal wrapped
        if group:
            holder = rev.element(kind)
            p_el.insert(list(p_el).index(group[0]), holder)
            for r in group:
                holder.append(r)
                if kind == "del":
                    for t in r.findall(".//" + W + "t"):
                        t.tag = W + "delText"
            group.clear()
            wrapped = True

    for child in list(p_el):
        if child.tag == W + "r" and unsafe_reason(child) is None:
            group.append(child)
        else:
            flush()
    flush()
    return wrapped


# --------------------------------------------------------------------------
# paragraph / row / cell / table constructors for revisions
# --------------------------------------------------------------------------

def make_deleted_paragraph(p_el, rev):
    """Deep-copy an OLD paragraph as fully deleted (runs + paragraph mark)."""
    copy_el = copy.deepcopy(p_el)
    wrap_runs(copy_el, rev, "del")
    mark_paragraph_mark(copy_el, rev, "del")
    return copy_el


def make_deleted_cell(tc_el, rev):
    cell = copy.deepcopy(tc_el)
    for p in cell.findall(W + "p"):
        wrap_runs(p, rev, "del")
    return cell


def make_deleted_row(tr_el, rev):
    row = copy.deepcopy(tr_el)
    mark_row(row, rev, "del")
    for tc in row.findall(W + "tc"):
        cell = make_deleted_cell(tc, rev)
        row.replace(tc, cell)
    return row


def make_deleted_table(tbl_el, rev):
    tbl = copy.deepcopy(tbl_el)
    for tr in tbl.findall(W + "tr"):
        row = make_deleted_row(tr, rev)
        tbl.replace(tr, row)
    return tbl


def mark_row(tr_el, rev, kind):
    trpr = tr_el.find(W + "trPr")
    if trpr is None:
        trpr = OxmlElement("w:trPr")
        tr_el.insert(0, trpr)
    trpr.insert(0, rev.element(kind))


def mark_cell_runs(tc_el, rev, kind) -> bool:
    changed = False
    for p in tc_el.findall(W + "p"):
        if wrap_runs(p, rev, kind):
            changed = True
    return changed


def mark_table_inserted(tbl_el, rev, stats):
    for tr in tbl_el.findall(W + "tr"):
        mark_row(tr, rev, "ins")
        for tc in tr.findall(W + "tc"):
            if mark_cell_runs(tc, rev, "ins"):
                stats["cells_marked_ins"] += 1


# --------------------------------------------------------------------------
# table diffing
# --------------------------------------------------------------------------

def table_key(tbl_el) -> str:
    rows = tbl_el.findall(W + "tr")
    first = ""
    if rows:
        cells = rows[0].findall(W + "tc")
        if cells:
            first = norm_text(" ".join(para_text(p) for p in cells[0].findall(W + "p")))
    return "\x00TBL\x00%d\x00%s" % (len(rows), first)


def table_header_text(tbl_el) -> str:
    """Header-row text, used to pair renumbered tables in a replace region.

    A table's number lives in the caption paragraph, not in the table object, so
    renumbering (DEDUPE-17) changes table order without changing the table itself.
    Pairing by position would then delete and re-insert whole tables; pairing by
    header text keeps the cell-level diff and the row-level revisions.  All w:t
    descendants are read so the helper also works before inserted runs are
    unwrapped from their w:ins wrappers.
    """
    rows = tbl_el.findall(W + "tr")
    if not rows:
        return ""
    return norm_text(" ".join(t.text or "" for t in rows[0].iter(W + "t")))


def cell_text(tc_el) -> str:
    return norm_text(" ".join(para_text(p) for p in tc_el.findall(W + "p")))


def diff_cell(old_tc, new_tc, rev, stats):
    """Word-level diff of one changed cell, paragraph-by-paragraph."""
    ops = old_tc.findall(W + "p")
    nps = new_tc.findall(W + "p")
    for k in range(min(len(ops), len(nps))):
        if norm_text(para_text(ops[k])) != norm_text(para_text(nps[k])):
            if para_is_section_break(nps[k]) or unsafe_reason(nps[k]) \
                    or para_is_section_break(ops[k]):
                stats["cells_skipped_unsafe"] += 1
                continue
            rebuild_para_content(nps[k], ops[k], nps[k], rev)
            stats["cells_diffed"] += 1
    for k in range(min(len(ops), len(nps)), len(nps)):   # paragraphs only in NEW
        if wrap_runs(nps[k], rev, "ins"):
            mark_paragraph_mark(nps[k], rev, "ins")
    for k in range(min(len(ops), len(nps)), len(ops)):   # paragraphs only in OLD
        if not has_external_refs(ops[k]) and not para_is_section_break(ops[k]):
            new_tc.append(make_deleted_paragraph(ops[k], rev))
            stats["cells_deleted_paras"] += 1


def diff_tables(old_tbl, new_tbl, rev, stats) -> bool:
    """Cell-by-cell comparison of two aligned tables; returns True if touched."""
    touched = False
    orows = old_tbl.findall(W + "tr")
    nrows = new_tbl.findall(W + "tr")
    for ri in range(min(len(orows), len(nrows))):
        ocells = orows[ri].findall(W + "tc")
        ncells = nrows[ri].findall(W + "tc")
        for ci in range(min(len(ocells), len(ncells))):
            if cell_text(ocells[ci]) != cell_text(ncells[ci]):
                diff_cell(ocells[ci], ncells[ci], rev, stats)
                touched = True
        for ci in range(min(len(ocells), len(ncells)), len(ncells)):  # NEW-only cell
            if mark_cell_runs(ncells[ci], rev, "ins"):
                stats["cells_marked_ins"] += 1
                touched = True
        for ci in range(min(len(ocells), len(ncells)), len(ocells)):  # OLD-only cell
            if not has_external_refs(ocells[ci]):
                nrows[ri].append(make_deleted_cell(ocells[ci], rev))
                stats["cells_deleted"] += 1
                touched = True
    anchor = nrows[-1] if nrows else old_tbl.find(W + "tblGrid")
    for ri in range(len(nrows), len(orows)):                 # rows only in OLD
        if not has_external_refs(orows[ri]):
            anchor.addnext(make_deleted_row(orows[ri], rev))
            anchor = anchor.getnext()
            stats["rows_deleted"] += 1
            touched = True
    for ri in range(len(orows), len(nrows)):                 # rows only in NEW
        mark_row(nrows[ri], rev, "ins")
        for tc in nrows[ri].findall(W + "tc"):
            if mark_cell_runs(tc, rev, "ins"):
                stats["cells_marked_ins"] += 1
        stats["rows_inserted"] += 1
        touched = True
    return touched


# --------------------------------------------------------------------------
# block model and alignment
# --------------------------------------------------------------------------

class Blocks:
    """Top-level body blocks with SequenceMatcher keys."""

    def __init__(self, body):
        self.kinds, self.els, self.keys = [], [], []
        sect = draw = 0
        for child in body.iterchildren():
            if child.tag == W + "p":
                self.kinds.append("p")
                self.els.append(child)
                if para_is_section_break(child):
                    sect += 1
                    self.keys.append("\x00SECT\x00%d" % sect)
                elif (child.find(".//" + W + "drawing") is not None
                      and para_text(child).strip() == ""):
                    draw += 1
                    self.keys.append("\x00DRAW\x00%d" % draw)
                else:
                    self.keys.append(norm_text(para_text(child)))
            elif child.tag == W + "tbl":
                self.kinds.append("tbl")
                self.els.append(child)
                self.keys.append(table_key(child))


class Generator:
    def __init__(self, old_blocks, new_blocks):
        self.old = old_blocks
        self.new = new_blocks
        self.rev = RevFactory()
        self.out = []          # ordered list of elements for the NEW body
        # Deleted-table output element -> pristine OLD table element.  The emitted
        # deletion copy has its runs wrapped in w:del, so it is unusable as the OLD
        # side of a later cell-level diff; the original block element is not.
        self.deleted_table_originals = {}
        self.stats = {
            "para_equal": 0, "para_modified": 0, "para_inserted": 0,
            "para_deleted": 0, "blocks_insert_skipped_unsafe": 0,
            "blocks_delete_skipped_unsafe": 0,
            "tables_equal": 0, "tables_diffed": 0, "tables_inserted": 0,
            "tables_deleted": 0,
            "cells_diffed": 0, "cells_marked_ins": 0, "cells_deleted": 0,
            "cells_deleted_paras": 0, "cells_skipped_unsafe": 0,
            "rows_inserted": 0, "rows_deleted": 0,
        }

    # -- paragraphs ----------------------------------------------------------

    def emit_equal(self, nj):
        self.stats["para_equal"] += 1
        self.out.append(self.new.els[nj])

    def emit_modified(self, oi, nj):
        rebuild_para_content(self.new.els[nj], self.old.els[oi], self.new.els[nj],
                             self.rev)
        self.stats["para_modified"] += 1
        self.out.append(self.new.els[nj])

    def emit_inserted(self, nj):
        el = self.new.els[nj]
        if para_is_section_break(el) or el.find(".//" + W + "drawing") is not None:
            self.stats["blocks_insert_skipped_unsafe"] += 1
        else:
            wrap_runs(el, self.rev, "ins")
            mark_paragraph_mark(el, self.rev, "ins")
            self.stats["para_inserted"] += 1
        self.out.append(el)

    def emit_deleted(self, oi):
        el = self.old.els[oi]
        if para_is_section_break(el) or el.find(".//" + W + "drawing") is not None \
                or has_external_refs(el):
            self.stats["blocks_delete_skipped_unsafe"] += 1
            return
        self.out.append(make_deleted_paragraph(el, self.rev))
        self.stats["para_deleted"] += 1

    # -- tables ----------------------------------------------------------

    def emit_table_equal(self, oi, nj):
        if diff_tables(self.old.els[oi], self.new.els[nj], self.rev, self.stats):
            self.stats["tables_diffed"] += 1
        else:
            self.stats["tables_equal"] += 1
        self.out.append(self.new.els[nj])

    def emit_table_inserted(self, nj):
        mark_table_inserted(self.new.els[nj], self.rev, self.stats)
        self.stats["tables_inserted"] += 1
        self.out.append(self.new.els[nj])

    def emit_table_deleted(self, oi):
        if has_external_refs(self.old.els[oi]):
            self.stats["blocks_delete_skipped_unsafe"] += 1
            return
        deleted = make_deleted_table(self.old.els[oi], self.rev)
        self.deleted_table_originals[id(deleted)] = self.old.els[oi]
        self.out.append(deleted)
        self.stats["tables_deleted"] += 1

    def emit_table_pair(self, oi, nj):
        """Replace-opcode table pairing: diff the two tables cell-by-cell."""
        if diff_tables(self.old.els[oi], self.new.els[nj], self.rev, self.stats):
            self.stats["tables_diffed"] += 1
        else:
            self.stats["tables_equal"] += 1
        self.out.append(self.new.els[nj])

    # -- opcode driver -------------------------------------------------------

    def run(self):
        old, new = self.old, self.new
        sm = difflib.SequenceMatcher(a=old.keys, b=new.keys, autojunk=False)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == "equal":
                for k in range(j2 - j1):
                    oi, nj = i1 + k, j1 + k
                    if new.kinds[nj] == "p":
                        self.emit_equal(nj)
                    else:
                        self.emit_table_equal(oi, nj)
            elif tag == "delete":
                for oi in range(i1, i2):
                    if old.kinds[oi] == "p":
                        self.emit_deleted(oi)
                    else:
                        self.emit_table_deleted(oi)
            elif tag == "insert":
                for nj in range(j1, j2):
                    if new.kinds[nj] == "p":
                        self.emit_inserted(nj)
                    else:
                        self.emit_table_inserted(nj)
            else:  # replace: pair tables with tables, paragraphs with paragraphs
                self.handle_replace(i1, i2, j1, j2)
        self.pair_orphan_tables()
        return self.out

    def pair_orphan_tables(self):
        """Pair a whole-table delete with a whole-table insert of the same table.

        SequenceMatcher can split a renumbered table into a delete opcode and an
        insert opcode when the row count changes as well (DEDUPE-17).  Treating
        that as a deleted table plus an inserted table is technically correct but
        loses every cell-level revision and bloats the tracked document.  Pair
        the orphans by header text and re-run the cell diff on the pristine OLD
        table element, keeping genuine deletions (e.g. the 39-row citation table
        that exists only in the 10-28 version) untouched.
        """
        def all_rows_marked(tbl_el, kind: str) -> bool:
            rows = tbl_el.findall(W + "tr")
            return bool(rows) and all(
                row.find(W + "trPr") is not None
                and row.find(W + "trPr").find(W + kind) is not None
                for row in rows
            )

        def unwrap_insertions(tbl_el) -> None:
            for ins in list(tbl_el.iter(W + "ins")):
                parent = ins.getparent()
                idx = list(parent).index(ins)
                for child in list(ins):
                    parent.insert(idx, child)
                    idx += 1
                parent.remove(ins)

        tables = [el for el in self.out if el.tag == W + "tbl"]
        deleted = [el for el in tables if all_rows_marked(el, "del")]
        inserted = [el for el in tables if all_rows_marked(el, "ins")]
        if not deleted or not inserted:
            return

        cand = []
        for d in deleted:
            old_el = self.deleted_table_originals.get(id(d), d)
            a = table_header_text(old_el).split()
            for n in inserted:
                b = table_header_text(n).split()
                if not a or not b:
                    continue
                r = difflib.SequenceMatcher(None, a, b).ratio()
                if r >= 0.6:
                    cand.append((r, d, n))
        cand.sort(key=lambda item: item[0], reverse=True)

        used_d, used_n = set(), set()
        for _r, d, n in cand:
            if id(d) in used_d or id(n) in used_n:
                continue
            used_d.add(id(d))
            used_n.add(id(n))
            unwrap_insertions(n)
            old_el = self.deleted_table_originals.get(id(d), d)
            self.out.remove(d)
            if diff_tables(old_el, n, self.rev, self.stats):
                self.stats["tables_diffed"] += 1
            else:
                self.stats["tables_equal"] += 1
            self.stats["tables_deleted"] -= 1
            self.stats["tables_inserted"] -= 1

    def pair_paragraphs(self, old_ps, new_ps):
        """Pair OLD and NEW paragraph indices inside a replace region.

        Greedy best-similarity matching on WORD-level difflib ratio pairs
        semantically related paragraphs even when the whole region changed.
        Unpaired paragraphs become clean delete / insert marks instead of a
        misleading word-diff between unrelated texts."""
        old, new = self.old, self.new
        cand = []
        for oi in old_ps:
            for nj in new_ps:
                if old.keys[oi] == new.keys[nj]:
                    cand.append((2.0, oi, nj))
                    continue
                r = difflib.SequenceMatcher(None, old.keys[oi].split(),
                                            new.keys[nj].split()).ratio()
                if r >= 0.2:
                    cand.append((r, oi, nj))
        cand.sort(reverse=True)
        used_o, used_n, pairs = set(), set(), {}
        for _r, oi, nj in cand:
            if oi in used_o or nj in used_n:
                continue
            used_o.add(oi)
            used_n.add(nj)
            pairs[nj] = oi
        return pairs

    def handle_replace(self, i1, i2, j1, j2):
        old, new = self.old, self.new
        old_idx = list(range(i1, i2))
        new_idx = list(range(j1, j2))
        # Pair tables by header similarity, not by position: DEDUPE-17 renumbers
        # and reorders the appended tables, while the table objects themselves stay
        # the same. Position pairing would turn a renumbered table into a wholesale
        # delete + insert and lose the cell-level revision marks.
        old_tbls = [i for i in old_idx if old.kinds[i] == "tbl"]
        new_tbls = [j for j in new_idx if new.kinds[j] == "tbl"]
        cand = []
        for oi in old_tbls:
            for nj in new_tbls:
                a = table_header_text(old.els[oi]).split()
                b = table_header_text(new.els[nj]).split()
                if not a or not b:
                    continue
                r = difflib.SequenceMatcher(None, a, b).ratio()
                # Identical headers are always a pair; otherwise require a clear
                # lexical overlap so an unrelated table is not diffed against this one.
                if r >= 0.6:
                    cand.append((r, oi, nj))
        cand.sort(reverse=True)
        used_o, used_n = set(), set()
        table_pairs = {}
        for _r, oi, nj in cand:
            if oi in used_o or nj in used_n:
                continue
            used_o.add(oi)
            used_n.add(nj)
            table_pairs[nj] = oi
        deleted_tbls = [i for i in old_tbls if i not in used_o]
        inserted_tbls = [j for j in new_tbls if j not in used_n]
        old_ps = [i for i in old_idx if old.kinds[i] == "p"]
        new_ps = [j for j in new_idx if new.kinds[j] == "p"]
        sim = self.pair_paragraphs(old_ps, new_ps)
        para_pairs = {}
        for nj, oi in sim.items():
            if old.keys[oi] == new.keys[nj] or para_is_section_break(new.els[nj]) \
                    or unsafe_reason(new.els[nj]) or para_is_section_break(old.els[oi]):
                para_pairs[nj] = None      # equal / cannot rewrite safely
            else:
                para_pairs[nj] = oi
        deleted_ps = [i for i in old_ps if i not in sim.values()]
        # NEW content in NEW order first (so inserted tables stay at their true
        # position), then the deleted OLD content at the end of the region --
        # the layout Word itself produces for replaced paragraphs
        for nj in new_idx:
            if nj in table_pairs:
                self.emit_table_pair(table_pairs[nj], nj)
            elif nj in para_pairs:
                oi = para_pairs[nj]
                if oi is None:
                    self.emit_equal(nj)
                else:
                    self.emit_modified(oi, nj)
            elif new.kinds[nj] == "p":
                self.emit_inserted(nj)
            else:
                self.emit_table_inserted(nj)
        for oi in deleted_tbls:
            self.emit_table_deleted(oi)
        for oi in deleted_ps:
            self.emit_deleted(oi)


def assemble_body(new_doc, out_elements):
    """Put the generated elements back into the NEW body, sectPr kept last."""
    body = new_doc.element.body
    for el in list(body.iterchildren()):
        if el.tag in (W + "p", W + "tbl"):
            body.remove(el)
    sectpr = body.find(W + "sectPr")
    if sectpr is None:
        for el in out_elements:
            body.append(el)
    else:
        pos = list(body).index(sectpr)
        for k, el in enumerate(out_elements):
            body.insert(pos + k, el)


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------

def color_revisions(doc):
    """Colour every insertion and deletion red: changed text is visible at a glance."""
    body = doc.element.body
    for kind in ("ins", "del"):
        for el in body.iter(W + kind):
            for r in el.iter(W + "r"):
                rpr = r.get_or_add_rPr()
                color = rpr.get_or_add_color()
                color.set(W + "val", "FF0000")


def main(argv):
    paths = argv[1:]
    if len(paths) == 0:
        old_p, new_p, out_p = DEFAULT_OLD, DEFAULT_NEW, DEFAULT_OUT
    elif len(paths) == 3:
        old_p, new_p, out_p = (Path(p) for p in paths)
    else:
        print(__doc__)
        return 2

    for label, p in (("old", old_p), ("new", new_p)):
        if not p.is_file():
            print(f"[make_tracked_changes] ERROR: {label} document not found: {p}",
                  file=sys.stderr)
            print("[make_tracked_changes] pass <old.docx> <new.docx> <out.docx>, or place "
                  "the baseline at outputs/paper/manuscript_en_polished.docx", file=sys.stderr)
            return 2

    old_doc = Document(str(old_p))
    new_doc = Document(str(new_p))

    old_blocks = Blocks(old_doc.element.body)
    new_blocks = Blocks(new_doc.element.body)

    gen = Generator(old_blocks, new_blocks)
    out_elements = gen.run()
    assemble_body(new_doc, out_elements)
    color_revisions(new_doc)
    new_doc.save(str(out_p))

    # counts from the file actually written
    saved = Document(str(out_p))
    root = saved.element.body.getroottree().getroot()
    ins_all = root.findall(".//" + W + "ins")
    del_all = root.findall(".//" + W + "del")
    size = out_p.stat().st_size

    s = gen.stats
    print("== make_tracked_changes ==")
    print(f"old: {old_p}")
    print(f"new: {new_p}")
    print("paragraph blocks: equal={} modified={} inserted={} deleted={} "
          "(insert skipped unsafe: {}, delete skipped unsafe: {})".format(
              s["para_equal"], s["para_modified"], s["para_inserted"],
              s["para_deleted"], s["blocks_insert_skipped_unsafe"],
              s["blocks_delete_skipped_unsafe"]))
    print("tables: equal(untouched)={} diffed={} inserted={} deleted={}".format(
        s["tables_equal"], s["tables_diffed"], s["tables_inserted"],
        s["tables_deleted"]))
    print("table detail: cells diffed={} cells marked ins={} cells deleted={} "
          "cell paras deleted={} rows ins={} rows del={} unsafe cells "
          "skipped={}".format(
              s["cells_diffed"], s["cells_marked_ins"], s["cells_deleted"],
              s["cells_deleted_paras"], s["rows_inserted"], s["rows_deleted"],
              s["cells_skipped_unsafe"]))
    print(f"w:ins elements in output: {len(ins_all)} (generated {gen.rev.count})")
    print(f"w:del elements in output: {len(del_all)}")
    print(f"output: {out_p} ({size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
