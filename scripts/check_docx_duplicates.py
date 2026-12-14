# -*- coding: utf-8 -*-
"""Detect adjacent duplicated CJK phrases in a DOCX (BUILD-05 regression guard).

The 05:17 CN build contained "评分评估运行于评分评估运行于评估形态的规则文件"
because it was rendered from a stale source; the current markdown render does not
repeat the phrase. This checker catches that class of defect without touching the
assembly script.

Usage (system python has python-docx):
    python -X utf8 scripts/check_docx_duplicates.py outputs/paper/manuscript_cn_formatted.docx
Exit 0 = no adjacent duplicate CJK phrase, 1 = found.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document

# 4-30 个连续汉字整体紧接重复一次，例如 "评分评估运行于评分评估运行于"。
_DUP_RE = re.compile(r"([\u4e00-\u9fff]{4,30})\1")


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("usage: python scripts/check_docx_duplicates.py <docx>", file=sys.stderr)
        return 2
    path = Path(argv[1])
    if not path.exists():
        print(f"[dup-check] missing {path}", file=sys.stderr)
        return 2
    doc = Document(str(path))
    hits: list[tuple[int, str, str]] = []
    for i, p in enumerate(doc.paragraphs):
        text = p.text or ""
        for m in _DUP_RE.finditer(text):
            hits.append((i, m.group(1), text[max(0, m.start() - 20):m.end() + 20]))
    for i, phrase, ctx in hits:
        print(f"[dup-check] paragraph {i}: repeated {phrase!r} | {ctx}")
    print(f"[dup-check] adjacent duplicate CJK phrases: {len(hits)}")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
