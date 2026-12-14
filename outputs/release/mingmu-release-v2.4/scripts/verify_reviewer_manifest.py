# -*- coding: utf-8 -*-
"""Recompute every SHA-256 listed in reviewer_package/MANIFEST.md and report mismatches."""
from __future__ import annotations

import hashlib
import io
import re
import sys
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)
ROOT = Path(".").resolve()


def find_package() -> Path:
    """Locate reviewer_package/ in the source repository or the deposited release root."""
    for rel in ("reviewer_package", "outputs/release/mingmu-release-v2.4/reviewer_package"):
        candidate = ROOT / rel
        if (candidate / "MANIFEST.md").is_file():
            return candidate
    return ROOT / "reviewer_package"


PKG = find_package()
MAN = PKG / "MANIFEST.md"

# C5/S9 quote raw-evidence paths in their text. The manifest hashes only the
# reviewer package, so a missing C5/Micromedex/S9 evidence file used to pass
# verification. These are the files the two documents point at, relative to the
# repository / release root.
EVIDENCE_DOCS = (
    "docs/manuscript_supplementary/S9_commercial_db_comparison.md",
    "docs/review_2026_12/C5_COMMERCIAL_DB_COMPARISON.md",
)
REQUIRED_EVIDENCE = (
    "docs/review_2026_12/data_collection/C5_commercial_db_query_sheet_filled.csv",
    "docs/review_2026_12/data_collection/micromedex_raw/queries_2026-12-08.jsonl",
    "docs/review_2026_12/data_collection/micromedex_raw/food_lexicon_audit.csv",
    "docs/review_2026_12/data_collection/micromedex_raw/saffron_query_2026-12-10.png",
    "docs/review_2026_12/data_collection/lexicomp_7cases_2026-12-10.json",
)
EVIDENCE_SUFFIXES = (".json", ".jsonl", ".csv", ".png")


def evidence_candidates(ref: str) -> list[Path]:
    """Resolve a path quoted by S9/C5 in the repository and the release layout.

    Both documents are written from the repository root, but S9 abbreviates the
    prefix to `data_collection/...`; older C5 copies use the pre-relocation flat
    `docs/review_2026_12/...` form. Accept those forms while requiring the
    canonical `docs/review_2026_12/data_collection/...` file to exist.
    """
    ref = ref.strip().strip("`")
    if not ref.endswith(EVIDENCE_SUFFIXES):
        return []
    if not (ref.startswith("data_collection/") or ref.startswith("docs/review_2026_12/")):
        return []
    candidates = [ROOT / ref]
    if ref.startswith("data_collection/"):
        candidates.append(ROOT / "docs/review_2026_12" / ref)
    if ref.startswith("docs/review_2026_12/") and "/data_collection/" not in ref:
        rest = ref[len("docs/review_2026_12/"):]
        candidates.append(ROOT / "docs/review_2026_12/data_collection" / rest)
    return candidates


def check_evidence_paths() -> int:
    missing = 0
    for rel in REQUIRED_EVIDENCE:
        if not (ROOT / rel).is_file():
            print(f"  EVIDENCE MISSING {rel}")
            missing += 1
    refs: set[str] = set()
    for rel in EVIDENCE_DOCS:
        doc = ROOT / rel
        if not doc.is_file():
            print(f"  EVIDENCE DOC MISSING {rel}")
            missing += 1
            continue
        refs.update(re.findall(r"`([^`]+)`", doc.read_text(encoding="utf-8")))
    checked = 0
    for ref in sorted(refs):
        candidates = evidence_candidates(ref)
        if not candidates:
            continue
        checked += 1
        if not any(c.is_file() for c in candidates):
            print(f"  EVIDENCE PATH UNRESOLVED {ref}")
            missing += 1
    print(f"[manifest] evidence refs={checked} required={len(REQUIRED_EVIDENCE)} missing={missing}")
    return missing


def main() -> int:
    if not MAN.exists():
        print(f"[manifest] missing {MAN}")
        return 2
    ok = bad = missing = 0
    listed: set[str] = set()
    for line in MAN.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^([0-9a-f]{64})\s{2}(.+)$", line.strip())
        if not m:
            continue
        digest, rel = m.group(1), m.group(2).strip()
        listed.add(rel)
        f = PKG / rel
        if not f.exists():
            print(f"  MISSING {rel}")
            missing += 1
            continue
        raw = f.read_bytes()
        got = hashlib.sha256(raw).hexdigest()
        if got == digest:
            ok += 1
        else:
            # Git line-ending conversion (core.autocrlf) can change CRLF/LF bytes on
            # checkout; accept the same content in either line-ending convention.
            lf = raw.replace(bytes([13, 10]), bytes([10]))
            crlf = lf.replace(bytes([10]), bytes([13, 10]))
            if (hashlib.sha256(lf).hexdigest() == digest
                    or hashlib.sha256(crlf).hexdigest() == digest):
                ok += 1
            else:
                print(f"  MISMATCH {rel}  manifest {digest}  actual {got}")
                bad += 1
    actual = {p.relative_to(PKG).as_posix() for p in PKG.rglob("*")
              if p.is_file() and p.relative_to(PKG).as_posix() != "MANIFEST.md"}
    unlisted = sorted(actual - listed)
    absent = sorted(listed - actual)
    for rel in unlisted:
        print(f"  UNLISTED {rel}")
    for rel in absent:
        print(f"  LISTED-BUT-ABSENT {rel}")
    print(f"[manifest] ok={ok} mismatch={bad} missing={missing} "
          f"listed={len(listed)} files={len(actual)} unlisted={len(unlisted)}")
    evidence_missing = check_evidence_paths()
    return 0 if (bad == 0 and missing == 0 and not unlisted and not absent
                 and evidence_missing == 0) else 1


if __name__ == "__main__":
    raise SystemExit(main())
