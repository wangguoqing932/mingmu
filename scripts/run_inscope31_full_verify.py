# -*- coding: utf-8 -*-
"""inscope-31 full_system 全新验证重评（2026-10-19 晚）。

触发原因：作者要求基线表进论文前，发现 inscope_v23_final.json（ee2f664，93.5%）
中 inscope_ext_yangcong_mannitol 一行记录 pred=low，但当前代码（规则臂与完整
agent 均已实测）判 medium=gold——记录文件与当前代码不可复现。温度 0 理论确定，
但 GLM 端点不保证逐位复现，且不排除原重跑脚本的 per_case 组装缺陷。
处理：不做局部修正，直接全新重评 31 例 full_system（1 seed，同 v2.3 协议），
以新文件为论文口径；原文件保留不动。
产出：outputs/inscope31_full_verify.jsonl + outputs/inscope31_full_verify.json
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

OUTL = ROOT / "outputs/inscope31_full_verify.jsonl"
OUTS = ROOT / "outputs/inscope31_full_verify.json"


def main() -> int:
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env", override=True)
    from run_phase5_eval import run_one
    from mingmu_agent.llm_client import DualLLMClient
    from mingmu_agent.safety_agent import SafetyAgent, SafetyAgentConfig

    cases = [json.loads(l) for l in (ROOT / "data/datasets/extval-literature-cases/cases_inscope.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(cases) == 31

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

    results = []
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = {ex.submit(run_one, c, "inscope", "full_system", 42, shared): c for c in cases}
        for i, f in enumerate(as_completed(futs), 1):
            results.append(f.result())
            print(f"  {i}/31 {futs[f].get('case_id')} -> {results[-1]['predicted_level']}")

    OUTL.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in results) + "\n", encoding="utf-8")

    n = len(results)
    correct = sum(1 for r in results if r["predicted_level"] == r["gold_level"])
    high_gold = [r for r in results if r["gold_level"] == "high"]
    high_tp = sum(1 for r in high_gold if r["predicted_level"] == "high")
    under = sum(1 for r in results if r["predicted_level"] not in ("error",) and
                r["gold_level"] == "high" and r["predicted_level"] != "high")
    # under-warning 按层级：判级低于 gold 一档以上（high→medium/low；medium→low）
    rank = {"low": 0, "unknown": 0, "medium": 1, "high": 2}
    under_any = sum(1 for r in results if r["predicted_level"] in rank and r["gold_level"] in rank
                    and rank[r["predicted_level"]] < rank[r["gold_level"]])
    summary = {
        "n": n, "accuracy": round(correct / n, 4), "correct": correct,
        "high_sensitivity": round(high_tp / len(high_gold), 4) if high_gold else None,
        "high_n": len(high_gold),
        "under_warning_high_only": under,
        "under_warning_any_level": under_any,
        "errors": [{"case_id": r["case_id"], "food": r["entity_a"], "drug": r["entity_b"],
                    "gold": r["gold_level"], "pred": r["predicted_level"],
                    "signals": r["signals_fired"]}
                   for r in results if r["predicted_level"] != r["gold_level"]],
        "protocol": "full_system, 1 seed (42), fresh re-run 2026-10-19 晚；"
                    "替代 inscope_v23_final.json 作为论文口径（该文件有一行不可复现）",
        "rules_sha256_16": __import__("hashlib").sha256(
            (ROOT / "configs/rules.yaml").read_bytes()).hexdigest()[:12],
    }
    OUTS.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k != "errors"}, ensure_ascii=False, indent=1))
    for e in summary["errors"]:
        print("  错例:", e["case_id"], e["food"], "×", e["drug"], "gold", e["gold"], "pred", e["pred"], e["signals"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
