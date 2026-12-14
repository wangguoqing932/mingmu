# -*- coding: utf-8 -*-
"""Replay the 1,320 graded predictions (intval 233 + inscope 31, five seeds)
with the current v2.4 SafetyAgent, for the MERGE-06 KG-coverage check.

The replay writes its own artefacts; it never touches
``outputs/baseline_predictions.jsonl`` (the delivered evaluation file).

Usage:
  python -X utf8 scripts/replay_graded_predictions.py [--workers 8] [--limit N]
"""
from __future__ import annotations

import argparse
import io
import json
import sys
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(".").resolve()
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8",
                              errors="replace", line_buffering=True)
sys.path.insert(0, str(ROOT / "src"))

from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / ".env", override=True)

SEEDS = [42, 123, 456, 789, 1024]
OUT = ROOT / "outputs/graded_replay_v24.json"
ROWS = ROOT / "outputs/graded_replay_v24.rows.jsonl"


def _read(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--limit", type=int, default=0, help="debug: cap task count")
    ap.add_argument("--no-arbiter", action="store_true",
                    help="skip LLM arbiter (KG coverage is a retrieval-path property; "
                         "arbiter only changes risk_level, not n_kg_evidence)")
    args = ap.parse_args()

    from mingmu_agent.evidence_store import EvidenceStore
    from mingmu_agent.lightrag_adapter import LightRAGAdapter
    from mingmu_agent.llm_client import DualLLMClient
    from mingmu_agent.safety_agent import SafetyAgent, SafetyAgentConfig

    adapter = LightRAGAdapter(working_dir=str(ROOT / "data/processed/lightrag_index"))
    if not getattr(adapter, "available", False):
        print("[FATAL] LightRAG index unavailable")
        return 1
    agent = SafetyAgent(
        evidence_store=EvidenceStore(),
        lightrag=adapter,
        llm_client=None if args.no_arbiter else DualLLMClient.from_env(),
        config=SafetyAgentConfig(
            use_lightrag=True, use_llm_arbiter=not args.no_arbiter, tiered_arbiter=True,
            kg_cache_path=str(ROOT / "data/processed/kg_query_cache.jsonl"),
        ),
    )

    cases: list[tuple[str, dict]] = []
    for c in _read(ROOT / "data/datasets/intval-exam-bank/cases.jsonl"):
        cases.append(("intval", c))
    for c in _read(ROOT / "data/datasets/extval-literature-cases/cases_inscope.jsonl"):
        cases.append(("inscope", c))

    tasks = []
    for ds, c in cases:
        cid = c.get("case_id") or c.get("item_id")
        for seed in SEEDS:
            tasks.append((ds, cid, c, seed))
    if args.limit:
        tasks = tasks[: args.limit]
    print(f"[plan] {len(tasks)} graded predictions (cases={len(cases)} x seeds={len(SEEDS)}) "
          f"workers={args.workers}")

    ROWS.write_text("", encoding="utf-8")
    lock = threading.Lock()
    done = 0
    t0 = time.time()

    def one(task):
        ds, cid, c, seed = task
        r = agent.evaluate(c.get("entity_a", ""), c.get("entity_b", ""),
                           patient_factors=c.get("patient_factors") or [],
                           case_id=f"{cid}_s{seed}")
        m = r.metadata or {}
        return {
            "dataset_id": ds,
            "case_id": cid,
            "seed": seed,
            "predicted_level": r.risk_assessment.risk_level.value,
            "predicted_confidence": r.risk_assessment.confidence_score,
            "signals_fired": [s.rule_id for s in r.risk_assessment.signals],
            "evidence_count": len(r.evidence),
            "kg_evidence_count": int(m.get("n_kg_evidence") or 0),
            "level_before_arbiter": m.get("level_before_arbiter"),
            "llm_role": m.get("llm_role"),
            "out_of_scope": m.get("out_of_scope"),
            "error": None,
        }

    rows: list[dict] = []
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futures = {ex.submit(one, t): t for t in tasks}
        for fut in as_completed(futures):
            ds, cid, c, seed = futures[fut]
            try:
                row = fut.result()
            except Exception as e:  # noqa: BLE001
                row = {"dataset_id": ds, "case_id": cid, "seed": seed,
                       "predicted_level": "error", "predicted_confidence": None,
                       "signals_fired": [], "evidence_count": 0,
                       "kg_evidence_count": 0, "error": f"{type(e).__name__}: {e}"[:200]}
            with lock:
                rows.append(row)
                with ROWS.open("a", encoding="utf-8") as fh:
                    fh.write(json.dumps(row, ensure_ascii=False) + "\n")
                done += 1
                if done % 50 == 0:
                    rate = done / max(time.time() - t0, 1)
                    print(f"  [{done}/{len(tasks)}] {rate:.2f}/s, "
                          f"ETA {(len(tasks) - done) / max(rate, 0.01) / 60:.0f} min")

    coverage = sum(1 for r in rows if (r.get("kg_evidence_count") or 0) >= 1)
    ge2 = sum(1 for r in rows if (r.get("kg_evidence_count") or 0) >= 2)
    summary = {
        "system_version": "mingmu-screening v2.4 (MERGE-06 cache/mode fix)",
        "arbiter_enabled": not args.no_arbiter,
        "note": ("arbiter disabled: n_kg_evidence is determined by the retrieval path "
                 "(quota merge) and is unchanged by the arbiter, which only adjusts risk_level"
                 if args.no_arbiter else "full v2.4 configuration"),
        "n_rows": len(rows),
        "n_kg_ge1": coverage,
        "n_kg_ge2": ge2,
        "coverage_rate_ge2": round(ge2 / len(rows), 4) if rows else 0.0,
        "kg_count_distribution": dict(Counter(r.get("kg_evidence_count") for r in rows)),
        "level_distribution": dict(Counter(r.get("predicted_level") for r in rows)),
        "errors": sum(1 for r in rows if r.get("error")),
        "elapsed_sec": round(time.time() - t0, 1),
        "kg_cache": "data/processed/kg_query_cache.jsonl",
        "seeds": SEEDS,
        "datasets": {"intval": len([c for d, c in cases if d == "intval"]),
                     "inscope": len([c for d, c in cases if d == "inscope"])},
    }
    OUT.write_text(json.dumps({"summary": summary, "predictions": rows},
                              ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[done] {json.dumps(summary, ensure_ascii=False)}")
    print(f"[out] {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
