# -*- coding: utf-8 -*-
"""Rebuild the English manuscript end to end and re-run both deterministic checks.

    assemble (markdown)  ->  make_docx (Word, needs the system Python: the venv has no
    python-docx)  ->  LibreOffice (PDF)  ->  gate + numbers audit  ->  copies into
    outputs/submission/

Stops at the first failing step. Run from the project root:
    .venv\\Scripts\\python.exe -X utf8 scripts/build_manuscript.py
"""
from __future__ import annotations

import io
import shutil
import subprocess
import sys
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)
ROOT = Path(".").resolve()
P = ROOT / "outputs/paper"
S = ROOT / "outputs/submission"
VENV_PY = ROOT / ".venv" / "Scripts" / "python.exe"
SOFFICE = Path(r"C:\Program Files\LibreOffice\program\soffice.exe")


def run(label: str, cmd: list[str], tail: int = 4, cwd: Path | None = None) -> None:
    r = subprocess.run(cmd, cwd=cwd or ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = (r.stdout or "") + (r.stderr or "")
    lines = [l for l in out.splitlines() if l.strip()]
    print(f"[{label}] exit={r.returncode}")
    for l in lines[-tail:]:
        print("    " + l[:200])
    if r.returncode != 0:
        for l in lines[-25:-tail]:
            print("    " + l[:200])
        raise SystemExit(f"[build] step failed: {label}")


def main() -> int:
    sys_py = shutil.which("python")
    assert sys_py, "system python not on PATH (python-docx lives there)"
    run("assemble", [str(VENV_PY), "-X", "utf8", "scripts/assemble_manuscript.py"])
    run("docx", [sys_py, "-X", "utf8", "scripts/make_docx.py", "en"])
    # PDF is produced by scripts/to_pdf.sh (Git Bash), not from here: on this machine
    # LibreOffice aborts (0xC0000409) whenever it is started from inside a Python process,
    # crashes on the Chinese-named project path and on a shared user profile, yet converts
    # normally from Git Bash inside an ASCII-only scratch directory with a private profile
    # (probed 2026-12-08: plain / no-capture / new-console / batch file / via bash all fail).
    print("[pdf] not built here — run:  bash scripts/to_pdf.sh")
    run("gate", [str(VENV_PY), "-X", "utf8", "scripts/gate_review_revision.py"], tail=1)
    run("audit", [str(VENV_PY), "-X", "utf8", "scripts/audit_claims_vs_artifacts.py"], tail=1)
    for src, dst in [("manuscript.en.md", "manuscript.en.md"),
                     ("manuscript_en_formatted.docx", "manuscript_en.docx"),
                     ("manuscript_en_formatted.pdf", "manuscript_en.pdf")]:
        if (P / src).exists():
            shutil.copy2(P / src, S / dst)
            print(f"[copy] {src} -> outputs/submission/{dst}  ({(S / dst).stat().st_size / 1024:.0f} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
