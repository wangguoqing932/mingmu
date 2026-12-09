# -*- coding: utf-8 -*-
"""PLAN §5.2 组件消融（顶刊审稿人必问）——5 配置 × intval+inscope × 5 seeds。

配置与数据来源（零/低 LLM 成本设计）：
  rule_only  —— 新跑：SafetyAgent(use_lightrag=False, use_llm_arbiter=False)，无 LLM 调用
  rule_kg    —— 新跑：SafetyAgent(use_lightrag=True,  use_llm_arbiter=False)，
                LLM 仅经 LightRAG 查询合成（同查询命中缓存，实际唯一查询 241 个）
  kg_only    —— 复用已有 pure 预测：baseline lightrag（图检索+LLM，无规则）
  llm_only   —— 复用已有预测：baseline pure_llm（直接问，无检索）
  full       —— 复用已有预测：full_system（v2.2 对照）

计分：phase5_scoring.score_group graded 语义（accuracy/high_sens/under_warning）。
输出：outputs/phase5_ablation.json + outputs/tables/ablation_matrix.csv

用法:
  python scripts/run_ablation.py            # 新跑 rule_only + rule_kg（--methods 语义）
  python scripts/run_ablation.py --resume   # 断点续跑
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import sys
import threading
import time
from pathlib import Path

ROOT = Path(".").resolve()
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from dotenv import load_dotenv
load_dotenv(ROOT / ".env", override=True)

from phase5_scoring import score_group  # noqa: E402

SEEDS = [42, 123, 456, 789, 1024]
ABL_OUT = ROOT / "outputs" / "ablation_predictions.jsonl"
LIGHTRAG_LOCK = threading.Lock()


def load_graded_cases() -> list[dict]:
    cases = []
    for ds_id, path, cid_key in [
        ("intval", ROOT / "data/datasets/intval-exam-bank/cases.jsonl", "item_id"),
        ("inscope", ROOT / "data/datasets/extval-literature-cases/cases_inscope.jsonl", "case_id"),
    ]:
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                c = json.loads(line)
                c["_ds"] = ds_id
                c["_cid"] = c.get(cid_key)
                cases.append(c)
    return cases


def display_name(x: str, side: str) -> str:
    try:
        if side == "a":
            from mingmu_agent.normalize import resolve_entity_a
            rec = resolve_entity_a(x)
            return rec.primary_name if rec is not None and rec.primary_name else x
        from mingmu_agent.normalize import resolve_entity_b
        rec = resolve_entity_b(x)
        return rec.generic_name if rec is not None and rec.generic_name else x
    except Exception:  # noqa: BLE001
        return x


def run_config(agent, cases, config_name, resume_keys) -> int:
    n_done = 0
    fh = ABL_OUT.open("a", encoding="utf-8")
    for c in cases:
        a_disp = display_name(c.get("entity_a") or "", "a")
        b_disp = display_name(c.get("entity_b") or "", "b")
        for seed in SEEDS:
            key = (config_name, c["_ds"], c["_cid"], seed)
            if key in resume_keys:
                continue
            t0 = time.time()
            try:
                report = agent.evaluate(c.get("entity_a") or "", c.get("entity_b") or "",
                                        patient_factors=c.get("patient_factors") or [],
                                        case_id=f"abl_{config_name}_{seed}")
                pred = {"level": report.risk_assessment.risk_level.value,
                        "conf": report.risk_assessment.confidence_score,
                        "signals": [s.rule_id for s in report.risk_assessment.signals],
                        "before_arb": report.metadata.get("level_before_arbiter")}
                err = None
            except Exception as e:  # noqa: BLE001
                pred, err = {"level": "error", "conf": None, "signals": [], "before_arb": None}, str(e)[:120]
            rec = {"ablation": config_name, "dataset_id": c["_ds"], "case_id": c["_cid"],
                   "seed": seed, "entity_a": a_disp, "entity_b": b_disp,
                   "patient_factors": c.get("patient_factors") or [],
                   "gold_level": c.get("gold_risk_level"), **pred,
                   "latency_sec": round(time.time() - t0, 2), "error": err}
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            fh.flush()
            n_done += 1
            if n_done % 200 == 0:
                print(f"  [{config_name}] {n_done} done")
    fh.close()
    return n_done


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--resume", action="store_true")
    a = ap.parse_args()

    rules_sha = hashlib.sha256((ROOT / "configs/rules.yaml").read_bytes()).hexdigest()
    cases = load_graded_cases()
    print(f"[ablation] graded cases: {len(cases)} (intval+inscope), rules_sha={rules_sha[:12]}")

    done_keys: set = set()
    if a.resume and ABL_OUT.exists():
        for l in ABL_OUT.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(l)
                done_keys.add((r["ablation"], r["dataset_id"], r["case_id"], r["seed"]))
            except Exception:  # noqa: BLE001
                pass
        print(f"[resume] {len(done_keys)} existing rows")

    from mingmu_agent.evidence_store import EvidenceStore
    from mingmu_agent.lightrag_adapter import LightRAGAdapter
    from mingmu_agent.safety_agent import SafetyAgent, SafetyAgentConfig

    store = EvidenceStore()
    adapter = LightRAGAdapter(working_dir=str(ROOT / "data/processed/lightrag_index"))
    agents = {
        "rule_only": SafetyAgent(evidence_store=store, lightrag=None, llm_client=None,
                                 config=SafetyAgentConfig(use_lightrag=False, use_llm_arbiter=False, kg_cache_path=str(ROOT / "data/processed/kg_query_cache.jsonl"))),
        "rule_kg": SafetyAgent(evidence_store=store, lightrag=adapter, llm_client=None,
                               config=SafetyAgentConfig(use_lightrag=adapter.available, use_llm_arbiter=False, kg_cache_path=str(ROOT / "data/processed/kg_query_cache.jsonl"))),
    }
    for name, ag in agents.items():
        t0 = time.time()
        n = run_config(ag, cases, name, done_keys)
        print(f"[{name}] {n} new predictions ({time.time()-t0:.0f}s)")

    # ── 汇合计分：新跑两配置 + 复用主预测三配置 ──
    abl_rows = [json.loads(l) for l in ABL_OUT.read_text(encoding="utf-8").splitlines() if l.strip()]
    main_preds = [json.loads(l) for l in (ROOT / "outputs/baseline_predictions.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    reuse_map = {"kg_only": "lightrag", "llm_only": "pure_llm", "full": "full_system"}

    result = {"config": {"seeds": SEEDS, "datasets": ["intval", "inscope"],
                          "rules_sha256_16": rules_sha[:16],
                          "reuse": "kg_only=lightrag, llm_only=pure_llm, full=full_system (from baseline_predictions.jsonl v2.2)"},
              "by_config": {}}
    csv_rows = []
    for cfg_name in ["rule_only", "rule_kg", "kg_only", "llm_only", "full"]:
        per_ds = {}
        for ds in ["intval", "inscope"]:
            if cfg_name in agents:
                plist = [{"predicted_level": r["level"], "gold_level": r["gold_level"]} for r in abl_rows
                         if r["ablation"] == cfg_name and r["dataset_id"] == ds]
            else:
                plist = [{"predicted_level": p["predicted_level"], "gold_level": p["gold_level"]} for p in main_preds
                         if p["baseline_method"] == reuse_map[cfg_name] and p["dataset_id"] == ds]
            s = score_group(plist, "graded")
            per_ds[ds] = s
            csv_rows.append([cfg_name, ds, s.get("n", 0), s.get("accuracy", ""),
                             s.get("high_sensitivity", ""), s.get("under_warning_rate", "")])
        result["by_config"][cfg_name] = per_ds

    (ROOT / "outputs/phase5_ablation.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    import csv as _csv
    with (ROOT / "outputs/tables/ablation_matrix.csv").open("w", encoding="utf-8", newline="") as fh:
        w = _csv.writer(fh)
        w.writerow(["ablation_config", "dataset", "n", "accuracy", "high_sensitivity", "under_warning_rate"])
        w.writerows(csv_rows)

    print("\n[ablation matrix]")
    for row in csv_rows:
        print(f"  {row[0]:10s} {row[1]:8s} n={row[2]:5d} acc={row[3]} high_sens={row[4]} under={row[5]}")
    print(f"\n[write] outputs/phase5_ablation.json + outputs/tables/ablation_matrix.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
