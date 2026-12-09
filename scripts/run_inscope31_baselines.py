# -*- coding: utf-8 -*-
"""inscope 31 例基线补跑（v2.3 数据集版本对齐，2026-10-19）。

背景：inscope 扩到 31 例后只有 full_system 重跑过（93.5%），三个基线
（naive_rag/lightrag/pure_llm）仍停留在旧 8 例冻结集——论文的基线对比表
口径分裂。本脚本在 31 例 × 5 seeds 上补跑三基线（GOAT 通道），
并附本地规则臂（rule_only/rule_kg，无 LLM 成本）。

复用 run_phase5_eval 的 run_one（同问题构造/同重试/同输出布局）。
断点续跑：outputs/inscope31_baselines.jsonl 已有 (case,method,seed) 跳过。
产出：outputs/inscope31_baselines.jsonl + outputs/inscope31_baselines_metrics.json
"""
from __future__ import annotations

import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))

OUT = ROOT / "outputs/inscope31_baselines.jsonl"
METRICS = ROOT / "outputs/inscope31_baselines_metrics.json"
SEEDS = [42, 123, 456, 789, 1024]
LLM_METHODS = ["pure_llm", "lightrag", "naive_rag"]
RULE_METHODS = ["rule_only", "rule_kg"]


def main() -> int:
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env", override=True)
    from run_phase5_eval import run_one, _read
    from mingmu_agent.evidence_store import EvidenceStore
    from mingmu_agent.llm_client import DualLLMClient
    from mingmu_agent.lightrag_adapter import LightRAGAdapter
    from mingmu_agent.safety_agent import SafetyAgent, SafetyAgentConfig

    cases = _read(ROOT / "data/datasets/extval-literature-cases/cases_inscope.jsonl")
    assert len(cases) == 31, f"expected 31 inscope cases, got {len(cases)}"

    done = set()
    if OUT.exists():
        for line in OUT.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                done.add((r["case_id"], r["baseline_method"], r["seed"]))
    todo = [(c, m, s) for c in cases for m in LLM_METHODS for s in SEEDS
            if (c.get("case_id"), m, s) not in done]
    print(f"inscope 31 例 × {len(LLM_METHODS)} 基线 × {len(SEEDS)} seeds = "
          f"{31*len(LLM_METHODS)*len(SEEDS)} 目标，待跑 {len(todo)}（GOAT）")

    llm = DualLLMClient.from_env()
    agent = SafetyAgent(lightrag=None, llm_client=llm,
                        config=SafetyAgentConfig(use_lightrag=True, use_llm_arbiter=True, tiered_arbiter=True, kg_cache_path=str(ROOT / "data/processed/kg_query_cache.jsonl")))
    store = EvidenceStore()
    adapter = LightRAGAdapter(working_dir=str(ROOT / "data/processed/lightrag_index"))
    shared = {"llm": llm, "agent": agent, "store": store, "adapter": adapter}

    if todo:
        with OUT.open("a", encoding="utf-8") as fh:
            with ThreadPoolExecutor(max_workers=6) as ex:
                futs = {ex.submit(run_one, c, "inscope", m, s, shared): (c, m, s)
                        for c, m, s in todo}
                for i, f in enumerate(as_completed(futs), 1):
                    c, m, s = futs[f]
                    try:
                        row = f.result()
                    except Exception as exc:  # noqa: BLE001
                        row = {"case_id": c.get("case_id"), "dataset_id": "inscope", "seed": s,
                               "baseline_method": m, "predicted_level": "error", "error": str(exc)[:150]}
                    fh.write(json.dumps(row, ensure_ascii=False) + "\n")
                    if i % 25 == 0 or i == len(todo):
                        fh.flush()
                        print(f"  {i}/{len(todo)} 完成")
    else:
        print("全部已完成（resume）")

    # ---- naive_rag 检索修正重跑（2026-10-19）----
    # 初版用中文显示名做关键词检索，跨语言打不中英文 PubMed 摘要 → 上下文稀薄 →
    # 接地全拒答（0.000）。修正=传实体 ID（与其代码注释声称的"与 full_system 实体
    # 制导检索对齐"一致），架构保持朴素单轮块填充不变。旧行备份后移除。
    import re as _re
    need = 31 * len(SEEDS)
    have_naive = sum(1 for line in OUT.read_text(encoding="utf-8").splitlines()
                     if line.strip() and json.loads(line).get("baseline_method") == "naive_rag")
    if have_naive > 0:  # 初版行存在 → 备份并清除，用修正版重跑
        bak = OUT.with_suffix(".jsonl.bak_naive_v1")
        if not bak.exists():
            keep = [l for l in OUT.read_text(encoding="utf-8").splitlines()
                    if l.strip() and json.loads(l).get("baseline_method") != "naive_rag"]
            others = [l for l in OUT.read_text(encoding="utf-8").splitlines()
                      if l.strip() and json.loads(l).get("baseline_method") == "naive_rag"]
            bak.write_text("\n".join(others) + "\n", encoding="utf-8")
            OUT.write_text("\n".join(keep) + "\n", encoding="utf-8")
            print(f"[naive_rag fix] 初版 {len(others)} 行已备份至 {bak.name}，重跑修正版")
    have_naive = sum(1 for line in OUT.read_text(encoding="utf-8").splitlines()
                     if line.strip() and json.loads(line).get("baseline_method") == "naive_rag")
    todo_naive = [(c, s) for c in cases for s in SEEDS]
    done_naive = set()
    for line in OUT.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            if r.get("baseline_method") == "naive_rag":
                done_naive.add((r["case_id"], r["seed"]))
    todo_naive = [(c, s) for c, s in todo_naive if (c.get("case_id"), s) not in done_naive]
    if todo_naive:
        print(f"[naive_rag fix] 重跑 {len(todo_naive)} 条（实体匹配检索，GOAT）")
        def naive_one(c, s):
            a_disp = c.get("entity_a"); b_disp = c.get("entity_b")
            question = f"{a_disp} 和 {b_disp} 同时使用有什么药物相互作用风险？"
            hits = store.retrieve(f"{a_disp} {b_disp} 药物相互作用", top_k=5,
                                  entity_a_id=c.get("entity_a_id"), entity_b_id=c.get("entity_b_id"))
            context = store.build_context(hits)
            resp = llm.complete(
                "基于以下证据片段回答药物-食物相互作用筛查问题。\n\n【证据】\n" + context +
                "\n\n【问题】" + question + "\n\n"
                "回答格式：LEVEL: <high|medium|low|unknown>\nREASON: <一句话>",
                system="你是药物-食物相互作用筛查器。仅基于提供的证据回答。")
            m = _re.search(r"(high|medium|low|unknown)", resp.text, _re.IGNORECASE)
            return {"case_id": c.get("case_id"), "dataset_id": "inscope", "seed": s,
                    "baseline_method": "naive_rag",
                    "gold_level": c.get("gold_risk_level"),
                    "predicted_level": m.group(1).lower() if m else "unknown",
                    "evidence_count": len(hits), "error": None}
        with OUT.open("a", encoding="utf-8") as fh:
            with ThreadPoolExecutor(max_workers=6) as ex:
                futs = {ex.submit(naive_one, c, s): (c, s) for c, s in todo_naive}
                for i, f in enumerate(as_completed(futs), 1):
                    try:
                        row = f.result()
                    except Exception as exc:  # noqa: BLE001
                        c, s = futs[f]
                        row = {"case_id": c.get("case_id"), "dataset_id": "inscope", "seed": s,
                               "baseline_method": "naive_rag", "predicted_level": "error",
                               "error": str(exc)[:150]}
                    fh.write(json.dumps(row, ensure_ascii=False) + "\n")
                    if i % 25 == 0 or i == len(todo_naive):
                        fh.flush()
                        print(f"  naive_rag fix {i}/{len(todo_naive)}")

    # ---- 规则臂（本地，无 LLM 成本）——与 run_ablation 同构 ---- #
    from mingmu_agent.normalize import resolve_entity_a, resolve_entity_b
    rule_agents = {
        "rule_only": SafetyAgent(evidence_store=store, lightrag=None, llm_client=None,
                                 config=SafetyAgentConfig(use_lightrag=False, use_llm_arbiter=False, kg_cache_path=str(ROOT / "data/processed/kg_query_cache.jsonl"))),
        "rule_kg": SafetyAgent(evidence_store=store, lightrag=adapter, llm_client=None,
                               config=SafetyAgentConfig(use_lightrag=adapter.available, use_llm_arbiter=False, kg_cache_path=str(ROOT / "data/processed/kg_query_cache.jsonl"))),
    }
    for m, ag in rule_agents.items():
        have = sum(1 for line in OUT.read_text(encoding="utf-8").splitlines()
                   if line.strip() and json.loads(line).get("baseline_method") == m)
        if have >= 31 * len(SEEDS):
            print(f"规则臂 {m}: 已有 {have} 条，跳过")
            continue
        print(f"规则臂 {m}: 跑 31×5 ...")
        with OUT.open("a", encoding="utf-8") as fh:
            for c in cases:
                for s in SEEDS:
                    if (c.get("case_id"), m, s) in done:
                        continue
                    try:
                        rep = ag.evaluate(c.get("entity_a") or "", c.get("entity_b") or "",
                                          patient_factors=c.get("patient_factors") or [],
                                          case_id=f"i31_{m}_{s}")
                        lvl = rep.risk_assessment.risk_level.value
                        err = None
                    except Exception as e:  # noqa: BLE001
                        lvl, err = "error", str(e)[:120]
                    fh.write(json.dumps({
                        "case_id": c.get("case_id"), "dataset_id": "inscope", "seed": s,
                        "baseline_method": m, "gold_level": c.get("gold_risk_level"),
                        "predicted_level": lvl, "error": err,
                    }, ensure_ascii=False) + "\n")
            fh.flush()
        print(f"规则臂 {m} 完成")

    # ---- 汇总指标 ---- #
    rows = [json.loads(l) for l in OUT.read_text(encoding="utf-8").splitlines() if l.strip()]
    from collections import Counter, defaultdict
    summary = {}
    for meth in LLM_METHODS + RULE_METHODS:
        sub = [r for r in rows if r["baseline_method"] == meth]
        lv = Counter(r["predicted_level"] for r in sub)
        eff = max(len(sub) - lv.get("error", 0), 1)
        acc = sum(1 for r in sub if r["predicted_level"] == r["gold_level"]) / eff
        tp = sum(1 for r in sub if r["predicted_level"] == "high" and r["gold_level"] == "high")
        fn = sum(1 for r in sub if r["predicted_level"] != "high" and r["gold_level"] == "high")
        fp = sum(1 for r in sub if r["predicted_level"] == "high" and r["gold_level"] != "high")
        summary[meth] = {
            "n": len(sub),
            "accuracy": round(acc, 3),
            "high_sensitivity": round(tp / (tp + fn), 3) if tp + fn else None,
            "high_precision": round(tp / (tp + fp), 3) if tp + fp else None,
            "level_distribution": {k: lv.get(k, 0) for k in ("high", "medium", "low", "unknown", "error")},
        }
    METRICS.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\n[summary] inscope-31 基线：")
    for m, s in summary.items():
        print(f"  {m:10s} n={s['n']:3d} acc={s['accuracy']} sens={s['high_sensitivity']} "
              f"dist={s['level_distribution']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
