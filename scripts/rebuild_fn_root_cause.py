# -*- coding: utf-8 -*-
"""Rebuild outputs/tables/fn_root_cause.csv from Table 7.

The old CSV carried a hand-written root-cause taxonomy ("rule-level under/over-grading")
that contradicted the published Table 7, where every rule-layer discordance is a
reference-construction artefact. Generating the CSV from the table keeps the two in
step (NUMBERS-04).

    python -X utf8 scripts/rebuild_fn_root_cause.py
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "outputs/tables/table7_failure_root_cause.md"
OUT = ROOT / "outputs/tables/fn_root_cause.csv"

HEADER = ["idx", "pair", "set", "error_type", "ref_to_majority",
          "rule_level_before_arbiter", "root_cause", "remediation"]


def main() -> int:
    rows = []
    for line in SRC.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) != 8 or not cells[0].isdigit():
            continue
        rows.append(cells)

    if len(rows) != 30:
        raise SystemExit(f"expected 30 Table 4 rows, found {len(rows)}")

    bad = [r[0] for r in rows if r[6] not in (
        "arbiter downgrade (KG-integrated arbiter is more active in the downgrading direction)",
        "arbiter upgrade above catalogue severity (over-warning)",
    ) and not r[6].startswith("reference-level artefact")]
    if bad:
        raise SystemExit("unexpected root-cause category in rows: " + ", ".join(bad))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(HEADER)
        w.writerows(rows)

    print(f"[fn] wrote {OUT} ({len(rows)} rows)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
