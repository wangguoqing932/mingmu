"""Check that the compression hit its word budgets without losing required qualifiers.

Three things are checked, all decidable:
  1. every section file is at or under its word budget
  2. every required qualifier string is still present in the file that must carry it
  3. the assembled manuscript contains no duplicate sentences (compression tends to leave
     orphans when paragraphs are merged)

Prints a machine-readable summary so a repair loop can route each failure to a file.

Run from the project root:
    .venv\\Scripts\\python.exe -X utf8 scripts/check_word_budget.py
Exit 0 = within budget and no losses. Exit 1 = at least one FAIL.
"""
from __future__ import annotations

import io
import json
import re
import sys
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)

ROOT = Path(".").resolve()
COMP = ROOT / "docs/review_2026_12/compression"
BUDGETS = json.loads((COMP / "budgets.json").read_text(encoding="utf-8"))["budgets"]
REQUIRED = json.loads((COMP / "required_strings.json").read_text(encoding="utf-8"))

RESULTS: list[tuple[bool, str, str, str]] = []


def check(cond: bool, where: str, name: str, why: str = "") -> None:
    RESULTS.append((bool(cond), where, name, "" if cond else why))


def normalise(t: str) -> str:
    return " ".join(t.lower().replace("\u2013", "-").replace("\u2014", "-").split())


def main() -> int:
    total_now = 0
    total_target = 0

    for path, spec in BUDGETS.items():
        p = ROOT / path
        if not p.exists():
            check(False, path, "file exists", "file is missing")
            continue
        text = p.read_text(encoding="utf-8")
        words = len(text.split())
        target = spec["target"]
        total_now += words
        total_target += target
        check(
            words <= target,
            path,
            f"word budget ({words} <= {target})",
            f"{words - target} words over budget; cut at least {words - target} more",
        )
        norm = normalise(text)
        for phrase, why in REQUIRED.get(path, []):
            check(
                normalise(phrase) in norm,
                path,
                f"keeps '{phrase}'",
                f"required qualifier lost ({why}) — restore it verbatim",
            )

    # duplicate-sentence check on the assembled manuscript
    ms_path = ROOT / "outputs/paper/manuscript.en.md"
    if ms_path.exists():
        ms = ms_path.read_text(encoding="utf-8")
        body = ms.split("## 1. Introduction")[1].split("## References")[0]
        sents = [
            normalise(s) for s in re.split(r"(?<=[.!?])\s+", body)
            if len(s.split()) >= 12
        ]
        seen: dict[str, int] = {}
        dups: list[str] = []
        for s in sents:
            if s in seen:
                dups.append(s[:110])
            else:
                seen[s] = 1
        check(
            not dups,
            "outputs/paper/manuscript.en.md",
            "no duplicated sentences",
            f"{len(dups)} sentence(s) appear twice, e.g. {dups[0] if dups else ''}",
        )
        # numeric integrity: the compression must not have altered any figure
        check(
            "0.914" in ms and "0.875" in ms and "0.680" in ms and "155/155" in ms,
            "outputs/paper/manuscript.en.md",
            "headline numbers intact",
            "a headline number was lost during compression",
        )
    else:
        check(False, "outputs/paper/manuscript.en.md", "manuscript assembled", "run assemble first")

    fails = [r for r in RESULTS if not r[0]]
    for ok, where, name, why in RESULTS:
        print(f"{'PASS' if ok else 'FAIL'} | {where} | {name}" + (f" | {why}" if why else ""))
    print(f"WORDTOTAL | {total_now} | {total_target}")
    print(f"SUMMARY | {len(RESULTS) - len(fails)} | {len(fails)}")
    return 0 if not fails else 1


if __name__ == "__main__":
    raise SystemExit(main())
