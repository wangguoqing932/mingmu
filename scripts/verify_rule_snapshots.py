# -*- coding: utf-8 -*-
"""Verify that the archived rule snapshots really explain the reported numbers.

Three checks, no LLM calls:
  1. each snapshot's sha256 matches the hash in its filename;
  2. against the shipped rules.yaml, every shared rule is field-identical once
     `citations` is removed (i.e. only citation metadata differs);
  3. replaying the deterministic rule engine over the 31-case external series
     gives the same fired rules and levels for the 353431ee snapshot as for the
     shipped file, and differs from 7d4e9406 only on the turmeric case.

Exit code 0 = all checks pass.
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(".").resolve()
sys.path.insert(0, str(ROOT / "src"))
from mingmu_agent.risk_rules import load_rules, match_rules  # noqa: E402
from mingmu_agent.schemas import EntityA, EntityB  # noqa: E402

SNAP = ROOT / "configs" / "snapshots"
SHIPPED = ROOT / "configs" / "rules.yaml"
FAILS: list[str] = []


def check(label: str, ok: bool, detail: str = "") -> None:
    print(f"[{'PASS' if ok else 'FAIL'}] {label} {detail}")
    if not ok:
        FAILS.append(label)


# ---------------------------------------------------------------- 1. hashes
def sha16(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:16]


snapshots = sorted(SNAP.glob("rules_*.yaml"))
# Three rule-file forms are cited in the manuscript: the v2.1 baseline (7d4e9406),
# the 2026-10-22 evaluated form (9ea0bd41) and the delivered file.  The third is a
# snapshot, not just the working tree, so that every arm's provenance is auditable.
check("three snapshots archived", len(snapshots) == 3, str([p.name for p in snapshots]))
for p in snapshots:
    expected = p.stem.split("_")[-1]
    check(f"{p.name} sha256 matches filename", sha16(p).startswith(expected), sha16(p))


# ------------------------------------------------- 2. field diff vs shipped
def load(path: Path) -> dict[str, dict]:
    return {r["id"]: r for r in yaml.safe_load(path.read_text(encoding="utf-8"))["rules"]}


shipped = load(SHIPPED)
for p in snapshots:
    snap = load(p)
    diffs = []
    for rid in set(shipped) & set(snap):
        a = {k: v for k, v in shipped[rid].items() if k != "citations"}
        b = {k: v for k, v in snap[rid].items() if k != "citations"}
        for k in set(a) | set(b):
            if a.get(k) != b.get(k):
                diffs.append(f"{rid}.{k}")
    # Documented correction: the turmeric rationale cited the review's PMID as if it
    # were the case report. The shipped rationale now names the case (28104136) and
    # keeps the review (28734960) as mechanism; logic/severity are unchanged.
    if diffs == ["turmeric_cyp3a4_immunosuppressant.rationale"]:
        old = snap["turmeric_cyp3a4_immunosuppressant"]["rationale"]
        new = shipped["turmeric_cyp3a4_immunosuppressant"]["rationale"]
        if ("（PMID 28734960 病例证据）" in old
                and "（PMID 28104136 病例证据；机制综述见 PMID 28734960）" in new):
            print("[NOTE] allowed rationale correction: turmeric case PMID 28734960 -> 28104136")
            diffs = []
    added = sorted(set(shipped) - set(snap))
    removed = sorted(set(snap) - set(shipped))
    check(f"{p.name}: no field differences beyond citations", not diffs, str(diffs[:5]))
    if p.name == "rules_7d4e9406.yaml":
        expected_delta = added == ["turmeric_cyp3a4_immunosuppressant"] and not removed
    else:
        # 353431ee and the 2026-10-22 evaluated form carry the same 16-rule set as
        # the delivered file; only citations/evidence/rationale differ.
        expected_delta = not added and not removed
    check(f"{p.name}: only expected rule-set delta", expected_delta,
          f"added={added} removed={removed}")


# ------------------------------------------- 3. functional replay, 31 cases
def split(v: str | None) -> list[str]:
    return [x.strip() for x in (v or "").replace("、", ";").replace(",", ";").split(";") if x.strip()]


A_rows = list(csv.DictReader((ROOT / "data/seed/entities_a.csv").open(encoding="utf-8-sig")))
B_rows = list(csv.DictReader((ROOT / "data/seed/entities_b.csv").open(encoding="utf-8-sig")))
A = {r["food_id"]: EntityA(entity_a_id=r["food_id"], primary_name=r["primary_name"], flags=split(r["flags"]))
     for r in A_rows}
B = {r["entity_b_id"]: EntityB(entity_b_id=r["entity_b_id"], generic_name=r["generic_name"], flags=split(r["flags"]))
     for r in B_rows}


def keymap(rows, idkey, namekey) -> dict[str, str]:
    out: dict[str, str] = {}
    for r in rows:
        for k in [r[idkey], r[namekey]] + split(r.get("aliases")):
            if k:
                out.setdefault(k.strip().lower(), r[idkey])
    return out


akey = keymap(A_rows, "food_id", "primary_name")
bkey = keymap(B_rows, "entity_b_id", "generic_name")

multi = [json.loads(l) for l in (ROOT / "outputs/inscope31_full_multirun.jsonl")
         .read_text(encoding="utf-8").splitlines() if l.strip()]
cases: dict[str, tuple] = {}
for r in multi:
    cases.setdefault(r["case_id"], (r["entity_a"], r["entity_b"], tuple(r.get("patient_factors") or [])))

rulesets = {"shipped": load_rules(SHIPPED),
            **{p.stem: load_rules(p) for p in snapshots}}


def fired(rules, a: str, b: str, factors):
    ai = akey.get(str(a).strip().lower())
    bi = bkey.get(str(b).strip().lower())
    if not ai or not bi:
        return None
    return sorted((s.rule_id, str(s.risk_level)) for s in match_rules(rules, A[ai], B[bi], list(factors)))


n_resolved = 0
diff_353, diff_7d = [], []
for cid, (a, b, factors) in cases.items():
    per = {name: fired(rules, a, b, factors) for name, rules in rulesets.items()}
    if per["shipped"] is None:
        continue
    n_resolved += 1
    if per["shipped"] != per["rules_353431ee"]:
        diff_353.append(cid)
    if per["shipped"] != per["rules_7d4e9406"]:
        diff_7d.append(cid)

check("all 31 cases resolve to registry entities", n_resolved == 31, f"{n_resolved}/31")
check("353431ee reproduces the shipped rule layer on all 31 cases", not diff_353, str(diff_353))
check("7d4e9406 differs only on the turmeric case", diff_7d == ["extval_28104136"], str(diff_7d))

print()
if FAILS:
    print("FAILED:", FAILS)
    raise SystemExit(1)
print("ALL RULE-SNAPSHOT CHECKS PASS")
