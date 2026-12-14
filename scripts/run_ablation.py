# -*- coding: utf-8 -*-
"""PLAN §5.2 组件消融（顶刊审稿人必问）——5 配置 × intval+inscope × 5 seeds。

配置与数据来源（零/低 LLM 成本设计）：
  rule_only  —— 新跑：SafetyAgent(use_lightrag=False, use_llm_arbiter=False)，无 LLM 调用
  rule_kg    —— 新跑：SafetyAgent(use_lightrag=True,  use_llm_arbiter=False)，
                LLM 仅经 LightRAG 查询合成（同查询命中缓存，实际唯一查询 241 个）
  rule_llm   —— 新跑（R2-6 匹配信息臂）：SafetyAgent(use_lightrag=False, use_llm_arbiter=True)，
                目录严重度 + LLM 仲裁、无 KG；与 rule_only 比隔离 LLM，与 full 比隔离 KG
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


def run_config(agent, cases, config_name, resume_keys, out_path: Path) -> int:
    n_done = 0
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fh = out_path.open("a", encoding="utf-8")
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
                meta = report.metadata or {}
                pred = {"level": report.risk_assessment.risk_level.value,
                        "conf": report.risk_assessment.confidence_score,
                        "signals": [s.rule_id for s in report.risk_assessment.signals],
                        "before_arb": meta.get("level_before_arbiter"),
                        # MERGE-06/METHODS-01：rule+KG 必须证明图检索块进了 top-k；0=无 KG 回退。
                        "n_kg_evidence": int(meta.get("n_kg_evidence") or 0),
                        "llm_role": meta.get("llm_role")}
                err = None
            except Exception as e:  # noqa: BLE001
                pred, err = {"level": "error", "conf": None, "signals": [], "before_arb": None,
                             "n_kg_evidence": 0, "llm_role": None}, str(e)[:120]
            # METHODS-01：rule+KG 每行都必须带图证据；0 表示走了无 KG 回退（索引不可用/
            # 检索空/异常），记成 rule+KG 就是把 rule_only 冒充成 KG 臂。立即中止。
            if config_name == "rule_kg" and int(pred.get("n_kg_evidence") or 0) <= 0:
                fh.close()
                print(f"[FATAL] rule+KG row without graph evidence: {c['_ds']}/{c['_cid']} "
                      f"seed={seed} (n_kg_evidence=0, level={pred['level']}, error={err}) — "
                      f"refusing to score a KG-less row as the rule+KG arm")
                raise SystemExit(1)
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
    ap.add_argument("--aggregate-only", action="store_true",
                    help="跳过新跑，只从冻结预测汇合计分（不调用任何 LLM）")
    ap.add_argument("--only", default="rule_only,rule_kg,rule_llm",
                    help="comma list of configs to run")
    ap.add_argument("--out", default=str(ABL_OUT), help="output jsonl (shard runs use their own file)")
    ap.add_argument("--shard", default="0/1", help="case shard k/n, e.g. 0/6")
    ap.add_argument("--rules-path", default="configs/rules.yaml",
                    help="rule snapshot used for the replayed arms (default: configs/rules.yaml)")
    ap.add_argument("--rules-sha", default=None,
                    help="pin the expected sha256 (hex prefix) of --rules-path; abort on mismatch")
    ap.add_argument("--eval-metrics", default="outputs/phase5_metrics.json",
                    help="metrics file whose config.rules_sha256 records the reused arms' rule form")
    a = ap.parse_args()

    out_path = Path(a.out)
    only = [x.strip() for x in a.only.split(",") if x.strip()]
    k, n = [int(x) for x in a.shard.split("/")]
    if not (0 <= k < n): raise SystemExit("bad --shard")
    # METHODS-03：out_path 以 'a' 打开，未加 --resume 时既不载入 skip 集也不去重；已有内容即拒绝。
    if out_path.exists() and out_path.stat().st_size > 0 and not (a.resume or a.aggregate_only):
        print(f"[FATAL] {out_path} already holds predictions and --resume was not passed; appending would duplicate every row (2x per arm) and change the Table 6 denominator — pass --resume or --out <new-path>"); return 2

    rules_path = Path(a.rules_path)
    if not rules_path.is_absolute():
        rules_path = ROOT / rules_path
    if not rules_path.exists():
        print(f"[FATAL] rules snapshot not found: {rules_path}")
        return 1
    rules_sha = hashlib.sha256(rules_path.read_bytes()).hexdigest()
    if a.rules_sha:
        pin = a.rules_sha.strip().lower()
        if not (rules_sha.startswith(pin) or pin.startswith(rules_sha)):
            print(f"[FATAL] rules pin mismatch: {rules_path} sha256={rules_sha[:16]} != {pin[:16]}")
            return 1
    eval_rules_sha = None
    eval_metrics = Path(a.eval_metrics)
    if not eval_metrics.is_absolute():
        eval_metrics = ROOT / eval_metrics
    if eval_metrics.exists():
        try:
            eval_rules_sha = json.loads(eval_metrics.read_text(encoding="utf-8")).get("config", {}).get("rules_sha256")
        except Exception as e:  # noqa: BLE001
            print(f"[warn] cannot read eval rules sha from {eval_metrics}: {e}")
    cases = load_graded_cases()
    cases = [c for i, c in enumerate(cases) if i % n == k]
    print(f"[ablation] shard {k}/{n}: {len(cases)} cases, only={only}, rules_sha={rules_sha[:12]}")

    done_keys: set = set()
    if a.resume and out_path.exists():
        for l in out_path.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(l)
                done_keys.add((r["ablation"], r["dataset_id"], r["case_id"], r["seed"]))
            except Exception:  # noqa: BLE001
                pass
        print(f"[resume] {len(done_keys)} existing rows in {out_path.name}")

    agents = {}
    if not a.aggregate_only:
        from mingmu_agent.evidence_store import EvidenceStore
        from mingmu_agent.lightrag_adapter import LightRAGAdapter
        from mingmu_agent.llm_client import DualLLMClient
        from mingmu_agent.safety_agent import SafetyAgent, SafetyAgentConfig

        store, adapter = EvidenceStore(), None
        if "rule_kg" in only:
            # v2.4 / METHODS-01：LightRAG 不可用即中止（同 run_phase5_eval.py:361-363），绝不静默退回 rule_only。
            try:
                adapter = LightRAGAdapter(working_dir=str(ROOT / "data/processed/lightrag_index"))
            except Exception as e:  # noqa: BLE001
                print(f"[FATAL] LightRAG adapter unavailable — rule+KG refuses to run KG-less: "
                      f"{type(e).__name__}: {e}")
                return 1
            if not getattr(adapter, "available", False):
                print("[FATAL] LightRAG index unavailable — rule+KG refuses to run KG-less")
                return 1
        if "rule_only" in only:
            agents["rule_only"] = SafetyAgent(
                evidence_store=store, lightrag=None, llm_client=None, config=SafetyAgentConfig(use_lightrag=False, use_llm_arbiter=False, rules_path=str(rules_path), kg_cache_path=str(ROOT / "data/processed/kg_query_cache.jsonl")))
        if "rule_kg" in only:
            agents["rule_kg"] = SafetyAgent(
                evidence_store=store, lightrag=adapter, llm_client=None, config=SafetyAgentConfig(use_lightrag=True, use_llm_arbiter=False, rules_path=str(rules_path), kg_cache_path=str(ROOT / "data/processed/kg_query_cache.jsonl")))
        if "rule_llm" in only:
            # METHODS-05：rule_llm 是 LLM-arbiter 臂，不是位级可复现的确定性重放。
            # 客户端降级（stub/无 key）时级别会原样保持规则值，跑出来的其实是 rule_only。
            if (llm_arb := DualLLMClient.from_env()).degraded:
                print(f"[FATAL] rule_llm needs a live LLM arbiter — client degraded ({llm_arb.label}); refusing to replay a rule-only run as the LLM arm")
                return 1
            agents["rule_llm"] = SafetyAgent(evidence_store=store, lightrag=None, llm_client=llm_arb,
                config=SafetyAgentConfig(use_lightrag=False, use_llm_arbiter=True, tiered_arbiter=True, rules_path=str(rules_path), kg_cache_path=str(ROOT / "data/processed/kg_query_cache.jsonl")))
        for name, ag in agents.items():
            t0 = time.time()
            n_done = run_config(ag, cases, name, done_keys, out_path)
            print(f"[{name}] {n_done} new predictions ({time.time()-t0:.0f}s)")
    else:
        print("[aggregate-only] skip new runs; scoring from frozen prediction files")

    if a.shard != "0/1" or out_path != ABL_OUT:
        print("[shard] skip aggregation; merge shards then run --aggregate-only")
        return 0

    # ── 汇合计分：新跑两配置 + 复用主预测三配置 ──
    abl_rows = [json.loads(l) for l in ABL_OUT.read_text(encoding="utf-8").splitlines() if l.strip()]
    # METHODS-01 门：rule+KG 臂每一行都必须带图证据计数且 > 0；否则该臂其实就是
    # rule_only（MERGE-06 的静默回退），不得作为 rule+KG 结果计分或写表。
    kg_rows = [r for r in abl_rows if r.get("ablation") == "rule_kg"]
    if not kg_rows:
        print("[FATAL] no rule_kg rows in ablation predictions — refusing to score a missing arm")
        return 1
    kg_zero = [r for r in kg_rows if int(r.get("n_kg_evidence") or 0) <= 0]
    if kg_zero:
        print(f"[FATAL] rule+KG arm has {len(kg_zero)}/{len(kg_rows)} rows with "
              f"n_kg_evidence=0 (first: {kg_zero[0].get('dataset_id')}/{kg_zero[0].get('case_id')}) "
              f"— the arm ran KG-less and cannot be reported as rule+KG")
        return 1
    print(f"[kg] rule_kg: {len(kg_rows)} rows, n_kg_evidence>0 in all, "
          f"mean={sum(int(r['n_kg_evidence']) for r in kg_rows)/len(kg_rows):.2f}")
    main_preds = [json.loads(l) for l in (ROOT / "outputs/baseline_predictions.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    # 修复（审查 19）：baseline_predictions.jsonl 不含 kg_only/llm_only 的 inscope 行，
    # inscope 复用臂改从 outputs/inscope31_baselines.jsonl 取数（各 155 条）。
    inscope_base = [json.loads(l) for l in (ROOT / "outputs/inscope31_baselines.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    reuse_map = {"kg_only": "lightrag", "llm_only": "pure_llm", "full": "full_system"}
    new_run_cfgs = {"rule_only", "rule_kg", "rule_llm"}  # 这三配置总是读 ablation_predictions.jsonl

    result = {"config": {"seeds": SEEDS, "datasets": ["intval", "inscope"],
                          "rules_path": rules_path.relative_to(ROOT).as_posix() if rules_path.is_relative_to(ROOT) else str(rules_path),
                          "rules_sha256_16": rules_sha[:16],
                          "eval_rules_sha256_16": (eval_rules_sha or "unknown")[:16],
                          "reuse": (
                              "kg_only=lightrag, llm_only=pure_llm, full=full_system. "
                              "intval kg_only/llm_only: 2026-10-08/09 v2.1 baseline rows of "
                              "baseline_predictions.jsonl, produced under the v2.1 rules snapshot "
                              "7d4e9406 (NOT eval_rules_sha256_16); inscope kg_only/llm_only: "
                              "2026-10-22 rows of inscope31_baselines.jsonl, produced under "
                              "eval_rules_sha256_16; full (both datasets): 2026-10-22 full_system rows "
                              "of baseline_predictions.jsonl under eval_rules_sha256_16; "
                              "rule_only/rule_kg/rule_llm: 2026-12-11 replay under rules_sha256_16 "
                              "(the delivered file this run names). Only the replay and the "
                              "inscope/full rows share a rule form; the intval reuse arms do not."
                          ),
                          # 见 outputs/phase5_provenance.json:4：v2.1 基线账本的规则快照 SHA。
                          "baseline_rules_sha256_16": "7d4e9406cb2b9362",
                          "provenance_by_arm": {
                              "rule_only": {"source": "outputs/ablation_predictions.jsonl", "run_date": "2026-12-11",
                                            "rules_sha256_16": rules_sha[:16], "deterministic": True, "llm_arbiter": False},
                              "rule_kg": {"source": "outputs/ablation_predictions.jsonl", "run_date": "2026-12-11",
                                          "rules_sha256_16": rules_sha[:16], "deterministic": True, "llm_arbiter": False},
                              "rule_llm": {"source": "outputs/ablation_predictions.jsonl", "run_date": "2026-12-11",
                                           "rules_sha256_16": rules_sha[:16], "deterministic": False, "llm_arbiter": True,
                                           "note": "LLM-arbiter arm, not bit-reproducible; " + (
                                               "llm_role recorded per row"
                                               if all("llm_role" in r for r in abl_rows if r.get("ablation") == "rule_llm")
                                               else "these frozen rows predate the llm_role field")},
                              "kg_only": {"intval": {"source": "outputs/baseline_predictions.jsonl", "run_date": "2026-10-08/09",
                                                     "rules_sha256_16": "7d4e9406cb2b9362"},
                                          "inscope": {"source": "outputs/inscope31_baselines.jsonl", "run_date": "2026-10-22",
                                                      "rules_sha256_16": (eval_rules_sha or "unknown")[:16]}},
                              "llm_only": {"intval": {"source": "outputs/baseline_predictions.jsonl", "run_date": "2026-10-08/09",
                                                      "rules_sha256_16": "7d4e9406cb2b9362"},
                                           "inscope": {"source": "outputs/inscope31_baselines.jsonl", "run_date": "2026-10-22",
                                                       "rules_sha256_16": (eval_rules_sha or "unknown")[:16]}},
                              "full": {"intval": {"source": "outputs/baseline_predictions.jsonl", "run_date": "2026-10-22",
                                                  "rules_sha256_16": (eval_rules_sha or "unknown")[:16]},
                                       "inscope": {"source": "outputs/baseline_predictions.jsonl", "run_date": "2026-10-22",
                                                   "rules_sha256_16": (eval_rules_sha or "unknown")[:16]}},
                          },
                          "kg_evidence": {
                              "rule_kg_rows": len(kg_rows),
                              "n_kg_ge1": sum(1 for r in kg_rows if int(r.get("n_kg_evidence") or 0) >= 1),
                              "mean_n_kg": round(sum(int(r.get("n_kg_evidence") or 0) for r in kg_rows)
                                                 / len(kg_rows), 3),
                          }},
              "by_config": {}}
    csv_rows = []
    for cfg_name in ["rule_only", "rule_kg", "rule_llm", "kg_only", "llm_only", "full"]:
        per_ds = {}
        for ds in ["intval", "inscope"]:
            if cfg_name in new_run_cfgs:
                plist = [{"predicted_level": r["level"], "gold_level": r["gold_level"]} for r in abl_rows
                         if r["ablation"] == cfg_name and r["dataset_id"] == ds]
            else:
                # kg_only/llm_only 的 inscope 行只在 inscope31_baselines.jsonl；
                # full 的 inscope 行（full_system）在 baseline_predictions.jsonl。
                if cfg_name == "full":
                    src = main_preds
                else:
                    src = inscope_base if ds == "inscope" else main_preds
                plist = [{"predicted_level": p["predicted_level"], "gold_level": p["gold_level"]} for p in src
                         if p["baseline_method"] == reuse_map[cfg_name] and p["dataset_id"] == ds]
            s = score_group(plist, "graded")
            per_ds[ds] = s
            csv_rows.append([cfg_name, ds, s.get("n", 0),
                             f"{s['accuracy']:.3f}" if "accuracy" in s else "",
                             f"{s['high_sensitivity']:.3f}" if "high_sensitivity" in s else "",
                             f"{s['under_warning_rate']:.3f}" if "under_warning_rate" in s else ""])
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
