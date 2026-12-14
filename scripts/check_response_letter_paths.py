# -*- coding: utf-8 -*-
"""Check that every repository path cited in the response letter exists.

Reads ``docs/review_2026_12/RESPONSE_TO_REVIEWERS.md`` and extracts every inline-code
token that looks like a repository path:

  * tokens containing ``/`` (root-relative paths and directories); or
  * tokens ending in a known file extension (``.md``, ``.py``, ``.json``, ...).

Resolution, in order:
  1. the token resolves from the repository root (a trailing ``/`` marks a directory);
  2. brace ranges are expanded (``outputs/figures/figure{1..5}_*``) and matched with
     ``glob``;
  3. a bare filename with no directory part is accepted only if at least one file with
     that basename exists in the working tree (e.g. ``severity_rubric.md`` cited from
     prose, deposited at ``docs/manuscript_supplementary/severity_rubric.md``).

Placeholders that are obviously not paths are ignored (empty tokens, tokens with
whitespace, and glob-only ``*`` patterns with no directory part).

Note: the figure binaries under ``outputs/figures/`` are build products (they are
gitignored), so the check is meant to run on a built working tree, as in the audit.

This is the prose analogue of the table-path fix in AUDIT_FIX D03: the letter's
"Files changed" table cited ``table4_failure_root_cause.md`` / ``table5_performance.md``
/ ``table6_ablation.md``, three files that do not exist (the shipped tables are
``table7_failure_root_cause.md`` / ``table6_performance.md`` / ``table5_ablation.md``),
and the error had propagated to the .docx and .pdf renderings.

Usage:
    python -X utf8 scripts/check_response_letter_paths.py [--letter PATH]

Exit code 0 = every cited path exists; 1 = at least one is missing.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_LETTER = ROOT / "docs/review_2026_12/RESPONSE_TO_REVIEWERS.md"

EXTS = (
    "md", "py", "json", "jsonl", "csv", "docx", "pdf", "yaml", "yml",
    "sh", "txt", "png", "svg", "tiff", "xlsx",
)
SKIP_DIRS = {".git", ".venv", "__pycache__", "node_modules", ".mypy_cache", ".pytest_cache"}
# Working drafts under these directories must not be what satisfies a bare-name citation:
# `manuscript.en.md` is meant to resolve to outputs/paper/, not to .tmp/pre_compression/.
TEMP_DIRS = {".tmp", "__pycache__"}

CODE_SPAN = re.compile(r"`([^`\n]+)`")
BRACE_RANGE = re.compile(r"\{(\d+)\.\.(\d+)\}")
PATH_EXT = re.compile(r"\.(" + "|".join(EXTS) + r")$", re.IGNORECASE)


def looks_like_path(token: str) -> bool:
    t = token.strip()
    if not t or any(c.isspace() for c in t):
        return False
    if t.startswith(("http://", "https://", "doi:", "PMID", "§")):
        return False
    if "/" in t:
        return True
    return bool(PATH_EXT.search(t))


def resolve(token: str) -> list[Path]:
    """Return the existing paths the token points at (empty list = missing)."""
    t = token.strip().rstrip(".,;:")
    # 1. direct root-relative hit (a trailing slash means "directory").
    direct = ROOT / t.rstrip("/")
    if direct.exists():
        return [direct]
    # 2. brace range -> glob.
    m = BRACE_RANGE.search(t)
    if m:
        lo, hi = int(m.group(1)), int(m.group(2))
        hits: list[Path] = []
        for i in range(lo, hi + 1):
            pat = t[: m.start()] + str(i) + t[m.end():]
            hits.extend(sorted(ROOT.glob(pat)))
        return hits
    # 3. any remaining glob pattern -> match it from the repository root.
    if "*" in t or "?" in t:
        return sorted(ROOT.glob(t))
    # 4. bare filename -> unique-by-basename anywhere in the tree.
    if "/" not in t:
        base = t.lstrip("./")
        hits = [
            p for p in ROOT.rglob(base)
            if not any(part in SKIP_DIRS for part in p.parts)
        ]
        # Prefer the shipped copy: shallow paths first, temporary working drafts last.
        hits.sort(key=lambda p: (
            any(part in TEMP_DIRS for part in p.relative_to(ROOT).parts),
            len(p.relative_to(ROOT).parts),
            str(p.relative_to(ROOT)),
        ))
        if hits and all(any(part in TEMP_DIRS for part in p.relative_to(ROOT).parts)
                        for p in hits):
            return []  # only a scratch copy exists: treat the citation as missing
        return hits
    return []


def scan(letter: Path) -> tuple[int, list[str]]:
    """Print one PASS/FAIL line per cited path; return (number of cited paths, missing)."""
    text = letter.read_text(encoding="utf-8")
    tokens = sorted({m.group(1) for m in CODE_SPAN.finditer(text)})
    cited = [t for t in tokens if looks_like_path(t)]

    missing: list[str] = []
    try:
        label = letter.relative_to(ROOT)
    except ValueError:
        label = letter
    print(f"[letter] {label}")
    print(f"[scan] {len(tokens)} inline-code tokens, {len(cited)} look like paths")
    for tok in cited:
        hits = resolve(tok)
        if hits:
            shown = hits[0].relative_to(ROOT) if hits[0].is_relative_to(ROOT) else hits[0]
            extra = f" (+{len(hits) - 1} more)" if len(hits) > 1 else ""
            print(f"[PASS] {tok} -> {shown}{extra}")
        else:
            missing.append(tok)
            print(f"[FAIL] {tok} -> not found")
    return len(cited), missing


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--letter", default=str(DEFAULT_LETTER),
                    help="response letter markdown (default: %(default)s)")
    args = ap.parse_args()

    letter = Path(args.letter)
    if not letter.is_absolute():
        letter = ROOT / letter
    total, missing = scan(letter)

    print(f"\n[summary] {total - len(missing)}/{total} cited paths exist")
    if missing:
        print("Missing:")
        for tok in missing:
            print(f"  - {tok}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
