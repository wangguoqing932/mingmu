# -*- coding: utf-8 -*-
"""Deterministic check: accepting every tracked revision must reproduce the final manuscript.

Compares the XML text stream of the tracked-changes docx (with w:ins unwrapped and w:del
removed) against the final docx. Exit 0 only when the two streams are byte-identical after
whitespace normalisation.

Usage:
  python scripts/verify_tracked_equals_final.py [tracked.docx] [final.docx]
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[1]
TRACKED = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "outputs/paper/manuscript_en_tracked_changes.docx"
FINAL = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "outputs/paper/manuscript_en_formatted.docx"


def accept(path: Path):
    doc = Document(str(path))
    body = doc.element.body
    for el in list(body.iter(qn("w:ins"))):
        parent = el.getparent()
        idx = parent.index(el)
        for child in list(el):
            parent.insert(idx, child)
            idx += 1
        parent.remove(el)
    for el in list(body.iter(qn("w:del"))):
        el.getparent().remove(el)
    return body


def text_of(body) -> str:
    return re.sub(r"\s+", " ", "".join(t.text or "" for t in body.iter(qn("w:t")))).strip()


def main() -> int:
    if not TRACKED.exists():
        print(f"[tracked-check] missing {TRACKED}", file=sys.stderr)
        return 2
    if not FINAL.exists():
        print(f"[tracked-check] missing {FINAL}", file=sys.stderr)
        return 2
    a = text_of(accept(TRACKED))
    b = text_of(Document(str(FINAL)).element.body)
    ok = a == b
    print(f"[tracked-check] tracked={len(a)} chars final={len(b)} chars equal={ok}")
    if not ok:
        i = next((k for k in range(min(len(a), len(b))) if a[k] != b[k]), min(len(a), len(b)))
        print(f"[tracked-check] first difference at char {i}", file=sys.stderr)
        print(f"  tracked: {a[max(0, i - 80):i + 160]}", file=sys.stderr)
        print(f"  final:   {b[max(0, i - 80):i + 160]}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
