# -*- coding: utf-8 -*-
"""Zip the release tree for the submission package.

The old zip was built before the reviewer-package manifest was regenerated, so a
reviewer who downloaded it saw stale hashes. This rebuilds the archive from the
current release tree and excludes byte-code caches.

    python -X utf8 scripts/build_release_zip.py
"""
from __future__ import annotations

import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "outputs/release/mingmu-release-v2.4"
# Neutral archive name: v2.4 is the artefact/run version, not a document version.
ARCNAME = "mingmu-release-artefacts-2026-12-10"
OUT = ROOT / "outputs/submission/UPLOAD_SET/03_Supplementary" / f"{ARCNAME}.zip"
SKIP_DIRS = {"__pycache__", ".pytest_cache", ".mypy_cache"}
SKIP_SUFFIX = {".pyc", ".pyo", ".tmp"}


def main() -> int:
    if not SRC.is_dir():
        raise SystemExit(f"release tree not found: {SRC}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    files = []
    for p in sorted(SRC.rglob("*")):
        if not p.is_file():
            continue
        if any(part in SKIP_DIRS for part in p.parts) or p.suffix in SKIP_SUFFIX:
            continue
        if p.resolve() == OUT.resolve():
            continue
        files.append(p)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for p in files:
            z.write(p, Path(ARCNAME) / p.relative_to(SRC))
    print(f"[release] {OUT} ({OUT.stat().st_size / 1024:.0f} KB, {len(files)} files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
