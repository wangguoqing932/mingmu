# -*- coding: utf-8 -*-
"""inscope-31 full_system 多次重评（5 runs，2026-10-19）。

背景：全新单次重评（inscope31_full_verify.json）得 83.9%，与记录文件 93.5% 不符
——LLM 仲裁层跨请求不稳定（升级底线只保护患者因素支撑的 HIGH，普通 medium 可被
仲裁降级，端点温度 0 也不保证逐位复现）。处理与论文既有方法学对齐（intval 用
"五 seeds、case-level majority"）：full_system 独立评估 5 次，报告
  ① per-case 多数决判级（headline 稳定数）
  ② 各次 accuracy 波动范围（稳定性披露）
  ③ 5-run 池化 n=155 指标（与基线 5-seed 池化 n=155 对齐比较）
seed 42 的 31 条已有（inscope31_full_verify.jsonl），只补 123/456/789/1024。
产出：outputs/inscope31_full_multirun.jsonl + _summary.json
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))

OUTL = ROOT / "outputs/inscope31_full_multirun.jsonl"
OUTS = ROOT / "outputs/inscope31_full_multirun_summary.json"
SEEDS = [42, 123, 456, 789, 1024]
RANK = {"low": 0, "unknown": 0, "medium": 1, "high": 2}


def main() -> int:
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env", override=True)
    from run_phase5_eval import run_one
    from mingmu_agent.llm_client import DualLLMClient
    from mingmu_agent.safety_agent import SafetyAgent, SafetyAgentConfig

    cases = [json.loads(l) for l in (ROOT / "data/datasets/extval-literature-cases/cases_inscope.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(cases) == 31

    rows = []
    if OUTL.exists():
        rows = [json.loads(l) for l in OUTL.read_text(encoding="utf-8").splitlines() if l.strip()]
    # seed-42 直接吸收已有验证结果（同协议同代码）
    if not any(r["seed"] == 42 for r in rows):
        for l in (ROOT / "outputs/inscope31_full_verify.jsonl").read_text(encoding="utf-8").splitlines():
            if l.strip():
                r = json.loads(l)
                r["seed"] = 42
                rows.append(r)
        print("[seed42] 吸收 inscope31_full_verify.jsonl 31 条")

    done = {(r["case_id"], r["seed"]) for r in rows}
    todo = [(c, s) for c in cases for s in SEEDS[1:] if (c.get("case_id"), s) not in done]
    print(f"待跑 {len(todo)} 条（4 seeds × 31，GOAT）")

    if todo:
        llm = DualLLMClient.from_env()
        from mingmu_agent.lightrag_adapter import LightRAGAdapter
        adapter = LightRAGAdapter(working_dir=str(ROOT / "data/processed/lightrag_index"))
        # v2.4：接入真实 adapter（此前 lightrag=None 使 KG 检索被静默跳过）；索引不可用即中止
        if not getattr(adapter, "available", False):
            print("[FATAL] LightRAG index unavailable — KG-integrated re-run refuses to run KG-less")
            return 1
        print("[kg] LightRAG adapter available=True")
        agent = SafetyAgent(lightrag=adapter, llm_client=llm,
                            config=SafetyAgentConfig(use_lightrag=True, use_llm_arbiter=True, tiered_arbiter=True, kg_cache_path=str(ROOT / "data/processed/kg_query_cache.jsonl")))
        shared = {"llm": llm, "agent": agent, "store": None, "adapter": adapter}
        with OUTL.open("a", encoding="utf-8") as fh:
            with ThreadPoolExecutor(max_workers=6) as ex:
                futs = {ex.submit(run_one, c, "inscope", "full_system", s, shared): (c, s)
                        for c, s in todo}
                for i, f in enumerate(as_completed(futs), 1):
                    r = f.result()
                    rows.append(r)
                    fh.write(json.dumps(r, ensure_ascii=False) + "\n")
                    if i % 20 == 0 or i == len(todo):
                        fh.flush()
                        print(f"  {i}/{len(todo)}")

    # ---- 汇总 ---- #
    by_run = {s: [r for r in rows if r["seed"] == s] for s in SEEDS}
    run_acc = {}
    for s in SEEDS:
        rr = [r for r in by_run[s] if r["predicted_level"] != "error"]
        run_acc[s] = round(sum(1 for r in rr if r["predicted_level"] == r["gold_level"]) / len(rr), 4)

    by_case = {}
    for r in rows:
        by_case.setdefault(r["case_id"], []).append(r)
    maj_rows = []
    for cid, rs in by_case.items():
        gold = rs[0]["gold_level"]
        cnt = Counter(r["predicted_level"] for r in rs if r["predicted_level"] != "error")
        maj = cnt.most_common(1)[0][0] if cnt else "error"
        maj_rows.append({"case_id": cid, "gold": gold, "pred": maj, "match": maj == gold})
    maj_acc = sum(1 for r in maj_rows if r["match"]) / len(maj_rows)

    pooled_n = len(rows)
    pooled_correct = sum(1 for r in rows if r["predicted_level"] == r["gold_level"] and r["predicted_level"] != "error")
    high_gold = [r for r in rows if r["gold_level"] == "high"]
    high_tp = sum(1 for r in high_gold if r["predicted_level"] == "high")
    under_any = sum(1 for r in rows if r["predicted_level"] in RANK and r["gold_level"] in RANK
                    and RANK[r["predicted_level"]] < RANK[r["gold_level"]])

    # 多数决错例
    maj_errors = [r for r in maj_rows if not r["match"]]

    summary = {
        "protocol": "full_system 5 independent runs (seeds 42/123/456/789/1024) on inscope-31; "
                    "majority-per-case headline + per-run spread + pooled n=155 (与基线池化对齐)",
        "rules_sha256_16": __import__("hashlib").sha256((ROOT / "configs/rules.yaml").read_bytes()).hexdigest()[:12],
        "system_version": "mingmu-screening v2.4 (KG-integrated retrieval + arbiter escalation floor)",
        "kg_integration": "v2.4 quota merge (kg_evidence_quota=2); index 7d4e9406 (stale, disclosed)",
        "per_run_accuracy": run_acc,
        "accuracy_spread": [min(run_acc.values()), max(run_acc.values())],
        "majority_accuracy": round(maj_acc, 4),
        "majority_correct": f"{sum(1 for r in maj_rows if r['match'])}/{len(maj_rows)}",
        "majority_errors": maj_errors,
        "pooled_n": pooled_n,
        "pooled_accuracy": round(pooled_correct / pooled_n, 4),
        "pooled_high_sensitivity": round(high_tp / len(high_gold), 4) if high_gold else None,
        "pooled_under_warning_any_level": round(under_any / pooled_n, 4),
        "arbiter_instability_note": "错例集中在仲裁降级（medium→low），升级底线仅保护患者因素支撑的 HIGH",
    }
    OUTS.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k != "majority_errors"}, ensure_ascii=False, indent=1))
    print("多数决错例:")
    for e in maj_errors:
        print("  ", e["case_id"], "gold", e["gold"], "maj", e["pred"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
