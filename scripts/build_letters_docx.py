# -*- coding: utf-8 -*-
"""Render the response letter and the revision cover letter to Word (PDF via to_pdf.sh).

Reuses the markdown renderer of build_supplementary_docx.py. The internal note block at the top
of the response letter is not rendered.

Needs the system Python (python-docx):
    python -X utf8 scripts/build_letters_docx.py
    bash scripts/to_pdf.sh response_to_reviewers cover_letter_revision
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

from docx import Document
from docx.shared import Cm, Pt

ROOT = Path(".").resolve()
sys.path.insert(0, str(ROOT / "scripts"))
import build_supplementary_docx as B  # noqa: E402  (guarded by __main__, safe to import)
import check_response_letter_paths as C  # noqa: E402  (AUDIT_FIX D03)

JOBS = [
    ("docs/review_2026_12/RESPONSE_TO_REVIEWERS.md", "response_to_reviewers"),
    ("outputs/submission/cover_letter_revision.en.md", "cover_letter_revision"),
]


def main() -> int:
    # AUDIT_FIX D03: gate the rendering on every repository path cited in the letter
    # existing. The 2026-12 letter cited three table files that do not exist
    # (table4_failure_root_cause.md / table5_performance.md / table6_ablation.md) and the
    # error was carried into the .docx and .pdf; this stops a repeat before rendering.
    total, missing = C.scan(ROOT / JOBS[0][0])
    print(f"[check] response letter paths: {total - len(missing)}/{total} exist")
    if missing:
        print("[check] refusing to render; missing cited paths: " + ", ".join(missing))
        return 1

    for src, name in JOBS:
        doc = Document()
        st = doc.styles["Normal"]
        st.font.name, st.font.size = B.FONT, Pt(10.5)
        s0 = doc.sections[0]
        s0.page_width, s0.page_height = Cm(21.0), Cm(29.7)
        # The cover letter must stay on one page; the response letter has no such constraint.
        margin = Cm(2.0) if name == "cover_letter_revision" else Cm(2.2)
        s0.top_margin = s0.bottom_margin = margin
        s0.left_margin = s0.right_margin = margin
        md = (ROOT / src).read_text(encoding="utf-8")
        # drop the internal note block (first blockquote that contains an internal marker)
        out, skipping = [], False
        for l in md.splitlines():
            if l.startswith("> ") and ("内部说明" in l or "写作纪律" in l):
                skipping = True
                continue
            if skipping:
                if l.startswith("> "):
                    continue
                skipping = False
            out.append(l)
        B.render(doc, "\n".join(out))
        if name == "cover_letter_revision":
            # One page: tighten paragraph spacing in the cover letter only.
            # BUILD-03: the 2026-12-11 revision grew past the page break by two lines;
            # trim paragraph spacing so the signature block stays on page 1.
            for p in doc.paragraphs:
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(1)
                p.paragraph_format.line_spacing = 1.0
        dst = ROOT / "outputs/paper" / f"{name}.docx"
        doc.save(dst)
        up = ROOT / "outputs/submission" / f"{name}.docx"
        shutil.copy2(dst, up)
        print(f"[letter] {up.relative_to(ROOT)}  ({up.stat().st_size / 1024:.0f} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
