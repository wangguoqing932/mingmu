# -*- coding: utf-8 -*-
"""Offline reviewer demo: score one food/herb x drug pair with the shipped rules and evidence.

No API key, no network, no LightRAG index: the deterministic rule layer, the registries and
the curated evidence store are enough. The LLM arbiter needs a live endpoint, and the endpoint
was not recorded (S7), so this offline demo reports the rule-level verdict and the retrieved
evidence only; the frozen five-run full-system outputs (2026-10-22 series) are in the reviewer
package.

Usage (from the repository root):
    python scripts/demo_case.py --food 银杏叶 --drug 华法林
    python scripts/demo_case.py --food "Ginkgo biloba" --drug warfarin --factor elderly_65_plus
    python scripts/demo_case.py --list-factors
"""
from __future__ import annotations

import argparse
import io
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)

from mingmu_agent.evidence_store import EvidenceStore  # noqa: E402
from mingmu_agent.llm_client import LLMClient, LLMConfig  # noqa: E402
from mingmu_agent.safety_agent import SafetyAgent, SafetyAgentConfig  # noqa: E402

FACTORS = ["elderly_65_plus", "renal_impairment", "long_term_anticoagulation", "diabetic"]


def main() -> int:
    ap = argparse.ArgumentParser(description="Offline Mingmu screening demo")
    ap.add_argument("--food", help="food or herb name (Chinese or English)")
    ap.add_argument("--drug", help="ophthalmic drug name (Chinese or English)")
    ap.add_argument("--factor", action="append", default=[], choices=FACTORS,
                    help="patient factor (repeatable)")
    ap.add_argument("--json", action="store_true", help="print the raw report fields as JSON")
    ap.add_argument("--example", action="store_true",
                    help="print the frozen Figure 2 worked example (Ginkgo biloba x warfarin; "
                         "file stem figure6_worked_example)")
    ap.add_argument("--list-factors", action="store_true")
    args = ap.parse_args()
    if args.list_factors:
        print("\n".join(FACTORS))
        return 0
    if args.example:
        ex = json.loads((ROOT / "demo/ginkgo_warfarin_example.json").read_text(encoding="utf-8"))
        print(f"Mingmu worked example (Figure 2; file stem figure6_worked_example) - "
              f"{ex['food']} x {ex['drug']} (PMID {ex['pmid']})")
        print(f"Rule layer: {ex['rule']['rule_id']} | {ex['rule']['level']} | {ex['rule']['class']}")
        print(f"Arbiter:    {ex['rule']['level']} -> {ex['final_level'].upper()}"
              f"  (frozen run seed {ex['seed']}; same in {ex['runs_upgraded']}/{ex['runs_total']} runs)")
        print(f"Report:     {ex['final_level'].upper()} | confidence {ex['confidence']:.3f}"
              f"  | reference {ex['reference'].upper()}")
        print("Evidence:")
        for j, e in enumerate(ex["evidence"], 1):
            print(f"  [EV{j}] level {e['level']} | {e['id']} | {e['title'][:80]}")
        print(ex["note"])
        return 0
    if not args.food or not args.drug:
        ap.error("--food and --drug are required (or use --list-factors)")

    agent = SafetyAgent(
        evidence_store=EvidenceStore(),
        lightrag=None,
        llm_client=LLMClient(LLMConfig(provider="stub")),
        config=SafetyAgentConfig(use_lightrag=False, use_llm_arbiter=False, top_k_evidence=5),
    )
    r = agent.evaluate(args.food, args.drug, args.factor, case_id="demo")
    if args.json:
        print(json.dumps({
            "food": r.entity_a, "drug": r.entity_b, "factors": r.patient_factors,
            "level_before_arbiter": r.metadata.get("level_before_arbiter"),
            "final_level": r.risk_assessment.risk_level.value,
            "confidence": round(float(r.risk_assessment.confidence), 3),
            "rules": [s.rule_id for s in r.risk_assessment.signals],
            "evidence": [{"id": e.evidence_id, "level": e.evidence_level,
                          "title": e.title} for e in r.evidence],
            "out_of_scope": r.metadata.get("out_of_scope"),
        }, ensure_ascii=False, indent=2))
        return 0

    print(f"\nMingmu offline demo — {r.entity_a} x {r.entity_b}"
          f"  (factors: {', '.join(r.patient_factors) or 'none'})")
    if r.metadata.get("out_of_scope"):
        print("Scope: OUT OF REGISTRY -> UNKNOWN (never LOW)")
        return 0
    print(f"Rule level (before arbitration): {r.metadata.get('level_before_arbiter')}")
    print(f"Final level (rule-only demo):    {r.risk_assessment.risk_level.value}"
          f"   confidence {float(r.risk_assessment.confidence):.3f}")
    print("\nFired rules:")
    for s in r.risk_assessment.signals:
        print(f"  [{s.risk_level.value.upper()}] {s.rule_id} ({s.risk_type})")
    print("\nEvidence (top 5):")
    for i, e in enumerate(r.evidence, 1):
        print(f"  [EV{i}] level {e.evidence_level} · {e.evidence_id} · {e.title[:80]}")
    print("\nNote: the LLM arbiter is not run offline; the endpoint serving the 2026-12-11")
    print("run was not recorded (S7). The frozen five-run arbiter outputs are deposited in")
    print("reviewer_package/predictions/.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
