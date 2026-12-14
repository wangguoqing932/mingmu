# -*- coding: utf-8 -*-
"""Flatten the tracked-changes document into a red-marked clean copy.

All inserted text becomes red, all deleted text is removed, and the Word revision
marks are dropped, so the file reads as the final manuscript with every changed
passage in red.

Run from the project root (system python):
    python -X utf8 scripts/make_redline.py [tracked.docx] [out.docx]
"""
from __future__ import annotations

import sys
from pathlib import Path

from docx import Document

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
ROOT = Path(".").resolve()
SRC = ROOT / "outputs/paper/manuscript_en_tracked_changes.docx"
OUT = ROOT / "outputs/paper/manuscript_en_redline.docx"
RED = "FF0000"


def main(argv: list[str]) -> int:
    src = Path(argv[1]) if len(argv) > 1 else SRC
    out = Path(argv[2]) if len(argv) > 2 else OUT
    doc = Document(str(src))
    body = doc.element.body

    # 1) rows deleted as a whole
    for tr in list(body.iter(W + "tr")):
        trpr = tr.find(W + "trPr")
        if trpr is not None and trpr.find(W + "del") is not None:
            tr.getparent().remove(tr)
    # 1b) a table whose rows were all deleted leaves an empty table object
    # (the 39-row citation appendix of the 10-28 version); drop it so the
    # redline has the same eight tables as the final manuscript.
    for tbl in list(body.iter(W + "tbl")):
        if tbl.find(W + "tr") is None:
            tbl.getparent().remove(tbl)

    # 2) drop deleted text and deleted paragraph marks
    for el in list(body.iter(W + "del")):
        el.getparent().remove(el)

    # 3) unwrap insertions, painting their runs red
    for el in list(body.iter(W + "ins")):
        for r in el.iter(W + "r"):
            rpr = r.get_or_add_rPr()
            color = rpr.get_or_add_color()
            color.set(W + "val", RED)
        parent = el.getparent()
        idx = list(parent).index(el)
        for child in list(el):
            parent.insert(idx, child)
            idx += 1
        parent.remove(el)

    # 4) row-level insertion markers
    for tr in body.iter(W + "tr"):
        trpr = tr.find(W + "trPr")
        if trpr is not None:
            for ins in trpr.findall(W + "ins"):
                trpr.remove(ins)

    out.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out))
    n_red = sum(1 for r in body.iter(W + "r")
                if (r.find(W + "rPr") is not None
                    and r.find(W + "rPr").find(W + "color") is not None
                    and (r.find(W + "rPr").find(W + "color").get(W + "val") or "").upper() == RED))
    print(f"[redline] {out}  ({out.stat().st_size / 1024:.0f} KB, {n_red} red runs)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
