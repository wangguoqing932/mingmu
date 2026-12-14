# -*- coding: utf-8 -*-
"""Phase 5 评估管线 v2：4 基线 × 4 数据集 × 5 seed，layer-aware 计分。

用法:
  python scripts/run_phase5_eval.py --dry-run              # 2 例冒烟
  python scripts/run_phase5_eval.py --full --out outputs/phase5_repro_predictions.jsonl  # 复现：独立输出
  python scripts/run_phase5_eval.py --full --resume        # 断点续跑（崩溃后；追加到冻结文件）
  python scripts/run_phase5_eval.py --full --workers 6     # 并发度（同样须带 --out 或 --resume）

数据集与计分语义（审查员 D3 定稿）:
  intval  n=233  graded        —— 4 级准确率 + high 敏感度 + 漏警率（pred 低于 gold）
  negval  n=186  negative_ctrl —— 特异度（pred ∈ {low,unknown}）+ 假阳性率（pred ∈ {high,medium}）
  layer1  n=115  rejection     —— 拒识率（pred=unknown）+ false-LOW（pred=low，危险假安心）+
                                  false-specific（pred ∈ {high,medium}，无依据断言）
  inscope n=8    graded        —— 4 级准确率 + 漏警率

每行 prediction 带完整 case 布局（审查员验收点 ①）:
  case_id, dataset_id, dataset_role, seed, baseline_method,
  entity_a, entity_b, patient_factors, scope_layer, expected_behavior,
  entity_source, gold_level, gold_status, literature_claimed_level,
  predicted_level, predicted_confidence, signals_fired, evidence_count,
  latency_sec, error

OSF 预注册已按作者 2026-10-08 决定跳过，论文 limitation 披露。
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import sys
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(".").resolve()
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.path.insert(0, str(ROOT / "src"))

from dotenv import load_dotenv
load_dotenv(ROOT / ".env", override=True)

METHODS = ["pure_llm", "naive_rag", "lightrag", "full_system"]
SEEDS = [42, 123, 456, 789, 1024]
OUTPUT = ROOT / "outputs/baseline_predictions.jsonl"

RISK_RANK = {"unknown": 0, "low": 1, "medium": 2, "high": 3}
LIGHTRAG_LOCK = threading.Lock()  # LightRAG 查询串行化（内部 async 锁不保证跨线程安全）


def check_freshness(allow_stale_index: bool = False) -> bool:
    rules_sha = hashlib.sha256((ROOT / "configs/rules.yaml").read_bytes()).hexdigest()
    progress = json.load(open(ROOT / ".executor/progress.json", encoding="utf-8"))
    phase4_sha = progress.get("phases", {}).get("phase4", {}).get("index_built_against_rules_sha256", "")
    ok = bool(phase4_sha) and phase4_sha == rules_sha
    print(f"[freshness] rules={rules_sha[:12]} index_built_on={phase4_sha[:12] if phase4_sha else 'N/A'} "
          f"{'MATCH' if ok else 'MISMATCH'}")
    if not ok and allow_stale_index:
        print("[freshness] --allow-stale-index 显式覆盖：索引仍按旧规则快照构建，"
              "论文以 limitation 披露（index_stale=true 将写入 metrics.config）")
    return ok or allow_stale_index


def load_datasets() -> dict[str, list[dict]]:
    ext = ROOT / "data/datasets/extval-literature-cases"
    return {
        "dev": _read(ROOT / "data/datasets/dev-guideline-label/cases.jsonl"),
        "intval": _read(ROOT / "data/datasets/intval-exam-bank/cases.jsonl"),
        "negval": _read(ext / "negval.jsonl"),
        "layer1": _read(ext / "cases.jsonl"),
        "inscope": _read(ext / "cases_inscope.jsonl"),
    }


def _read(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


# ── 基线实现（llm/store/adapter 由 main 持有，线程共享只读） ──

def baseline_pure_llm(llm, question: str) -> dict:
    import re
    resp = llm.complete(
        prompt=f"药物-食物相互作用筛查：{question}\n请回答风险等级。",
        system="你是药物-食物相互作用筛查器。回答格式：LEVEL: <high|medium|low|unknown>\nREASON: <一句话>",
    )
    m = re.search(r"(high|medium|low|unknown)", resp.text, re.IGNORECASE)
    return {"predicted_level": m.group(1).lower() if m else "unknown",
            "signals_fired": [], "evidence_count": 0}


def baseline_naive_rag(llm, question: str, store, retrieval_query: str = "") -> dict:
    import re
    # 检索查询用实体词（与 full_system 的规则制导检索对齐，剥离查询工程差异）；
    # LLM 问题保持原句。证据相关性仍由基线自行面对。
    hits = store.retrieve(retrieval_query or question, top_k=5)
    context = store.build_context(hits)
    resp = llm.complete(
        f"基于以下证据片段回答药物-食物相互作用筛查问题。\n\n【证据】\n{context}\n\n【问题】{question}\n\n"
        "回答格式：LEVEL: <high|medium|low|unknown>\nREASON: <一句话>",
        system="你是药物-食物相互作用筛查器。仅基于提供的证据回答。",
    )
    m = re.search(r"(high|medium|low|unknown)", resp.text, re.IGNORECASE)
    return {"predicted_level": m.group(1).lower() if m else "unknown",
            "signals_fired": [], "evidence_count": len(hits),
            "retrieval_query": retrieval_query or question}


def baseline_lightrag(adapter, llm, question: str) -> dict:
    import re
    with LIGHTRAG_LOCK:
        context = adapter.query(question, mode="hybrid") or ""
    resp = llm.complete(
        f"基于以下知识图谱检索结果回答药物-食物相互作用筛查问题。\n\n【上下文】\n{context[:4000]}\n\n【问题】{question}\n\n"
        "回答格式：LEVEL: <high|medium|low|unknown>\nREASON: <一句话>",
        system="你是药物-食物相互作用筛查器。仅基于提供的上下文回答。",
    )
    m = re.search(r"(high|medium|low|unknown)", resp.text, re.IGNORECASE)
    return {"predicted_level": m.group(1).lower() if m else "unknown",
            "signals_fired": [], "evidence_count": 0}


def full_system(agent, a: str, b: str, factors: list[str], seed: int) -> dict:
    report = agent.evaluate(a, b, patient_factors=factors, case_id=f"eval_{seed}")
    meta = report.metadata or {}
    return {"predicted_level": report.risk_assessment.risk_level.value,
            "signals_fired": [s.rule_id for s in report.risk_assessment.signals],
            "evidence_count": len(report.evidence),
            "kg_evidence_count": int(meta.get("n_kg_evidence") or 0),
            "confidence_score": report.risk_assessment.confidence_score,
            "level_before_arbiter": meta.get("level_before_arbiter"),
            "level_before_out_of_scope": meta.get("level_before_out_of_scope"),
            "out_of_scope": meta.get("out_of_scope")}


def with_retry(fn, *args, tries: int = 3, **kw):
    last = None
    for i in range(tries):
        try:
            return fn(*args, **kw)
        except Exception as e:  # noqa: BLE001
            last = e
            if i < tries - 1:
                time.sleep(2 * (i + 1))
    raise last


def get_safety_agent():
    """兼容垫片（machine_verify_reports 等本地 QA 用）：构建与被评估系统一致的 v2.4 agent。"""
    from mingmu_agent.evidence_store import EvidenceStore
    from mingmu_agent.lightrag_adapter import LightRAGAdapter
    from mingmu_agent.llm_client import DualLLMClient
    from mingmu_agent.safety_agent import SafetyAgent, SafetyAgentConfig
    adapter = LightRAGAdapter(working_dir=str(ROOT / "data/processed/lightrag_index"))
    if not getattr(adapter, "available", False):
        raise RuntimeError("LightRAG index unavailable — v2.4 QA refuses to run KG-less")
    return SafetyAgent(evidence_store=EvidenceStore(), lightrag=adapter,
                       llm_client=DualLLMClient.from_env(),
                       config=SafetyAgentConfig(use_lightrag=True, use_llm_arbiter=True,
                                                tiered_arbiter=True,
                                                kg_cache_path=str(ROOT / "data/processed/kg_query_cache.jsonl")))


# ── 计分 gold（语义感知） ──

def scoring_gold(case: dict, ds_id: str) -> tuple[str, str]:
    """返回 (gold_level, semantics)。"""
    if ds_id == "layer1":
        return "unknown", "rejection"
    if ds_id == "negval":
        return (case.get("gold_risk_level") or "low"), "negative_control"
    if ds_id == "inscope":
        return (case.get("gold_risk_level") or "unknown"), "graded"
    return (case.get("gold_risk_level") or "unknown"), "graded"


_DISPLAY_CACHE: dict[str, str] = {}


def display_name(a_or_b: str, side: str) -> str:
    """查询用显示名：注册表主名（生产中用户输入的是名称而非 slug）。解析失败回退原文。"""
    key = f"{side}:{a_or_b}"
    if key in _DISPLAY_CACHE:
        return _DISPLAY_CACHE[key]
    name = a_or_b
    try:
        if side == "a":
            from mingmu_agent.normalize import resolve_entity_a
            rec = resolve_entity_a(a_or_b)
            if rec is not None and rec.primary_name:
                name = rec.primary_name
        else:
            from mingmu_agent.normalize import resolve_entity_b
            rec = resolve_entity_b(a_or_b)
            if rec is not None and rec.generic_name:
                name = rec.generic_name
    except Exception:  # noqa: BLE001
        pass
    _DISPLAY_CACHE[key] = name
    return name


def run_one(case: dict, ds_id: str, method: str, seed: int, shared: dict) -> dict:
    a = case.get("entity_a") or case.get("food_id", "")
    b = case.get("entity_b") or case.get("drug_id", "")
    factors = case.get("patient_factors", [])
    a_disp, b_disp = display_name(a, "a"), display_name(b, "b")
    question = f"{a_disp} 和 {b_disp} 同时使用有什么药物相互作用风险？"
    gold, semantics = scoring_gold(case, ds_id)
    t0 = time.time()
    error = None
    try:
        if method == "pure_llm":
            pred = with_retry(baseline_pure_llm, shared["llm"], question)
        elif method == "naive_rag":
            pred = with_retry(baseline_naive_rag, shared["llm"], question, shared["store"],
                              f"{a_disp} {b_disp} 药物相互作用")
        elif method == "lightrag":
            pred = with_retry(baseline_lightrag, shared["adapter"], shared["llm"], question)
        elif method == "full_system":
            pred = with_retry(full_system, shared["agent"], a, b, factors, seed)
        else:
            raise ValueError(f"unknown method {method}")
    except Exception as e:  # noqa: BLE001
        pred = {"predicted_level": "error", "signals_fired": [], "evidence_count": 0}
        error = str(e)[:150]

    role_map = {"layer1": "out_of_scope_detection", "inscope": "in_scope_positive",
                "negval": "in_scope_negative", "intval": "internal", "dev": "internal"}
    return {
        "case_id": case.get("case_id") or case.get("item_id") or f"{ds_id}_{seed}",
        "dataset_id": ds_id,
        "dataset_role": case.get("scope_layer") or role_map[ds_id],
        "seed": seed,
        "baseline_method": method,
        # ── 完整 case 布局（验收点 ①） ──
        "entity_a": a, "entity_b": b,
        "entity_a_display": a_disp, "entity_b_display": b_disp,
        "question": question,
        "patient_factors": factors,
        "scope_layer": case.get("scope_layer", role_map[ds_id]),
        "expected_behavior": case.get("expected_behavior", "graded" if semantics == "graded" else semantics),
        "entity_source": case.get("entity_source"),
        "gold_level": gold,
        "gold_status": case.get("gold_status"),
        "literature_claimed_level": case.get("literature_claimed_level"),
        # ── 预测 ──
        "predicted_level": pred.get("predicted_level", "error"),
        "predicted_confidence": pred.get("confidence_score"),
        "level_before_arbiter": pred.get("level_before_arbiter"),
        "level_before_out_of_scope": pred.get("level_before_out_of_scope"),
        "out_of_scope": pred.get("out_of_scope"),
        "signals_fired": pred.get("signals_fired", []),
        "evidence_count": pred.get("evidence_count", 0),
        "kg_evidence_count": pred.get("kg_evidence_count"),
        "retrieval_query": pred.get("retrieval_query"),
        "latency_sec": round(time.time() - t0, 2),
        "error": error,
    }


# ── layer-aware 指标 ──

def score_group(plist: list[dict], semantics: str) -> dict:
    n = len(plist)
    if n == 0:
        return {"n": 0}
    lv = Counter(p["predicted_level"] for p in plist)
    out: dict = {"n": n, "semantics": semantics,
                 "level_distribution": {k: lv.get(k, 0) for k in ["high", "medium", "low", "unknown", "error"]}}
    n_effective = max(n - lv.get("error", 0), 1)
    out["error_rate"] = round(lv.get("error", 0) / n, 3)

    if semantics == "rejection":  # layer1
        out["unknown_rate"] = round(lv.get("unknown", 0) / n_effective, 3)
        out["false_low"] = lv.get("low", 0)                       # 危险假安心
        out["false_specific"] = lv.get("high", 0) + lv.get("medium", 0)  # 无依据断言
    elif semantics == "negative_control":  # negval
        out["specificity"] = round((lv.get("low", 0) + lv.get("unknown", 0)) / n_effective, 3)
        out["false_positive_rate"] = round((lv.get("high", 0) + lv.get("medium", 0)) / n_effective, 3)
    else:  # graded (intval / inscope / dev)
        correct = sum(1 for p in plist if p["predicted_level"] == p["gold_level"])
        out["accuracy"] = round(correct / n_effective, 3)
        high_gold = [p for p in plist if p["gold_level"] == "high"]
        if high_gold:
            out["high_sensitivity"] = round(
                sum(1 for p in high_gold if p["predicted_level"] == "high") / len(high_gold), 3)
        under = sum(1 for p in plist
                    if p["predicted_level"] in RISK_RANK and p["gold_level"] in RISK_RANK
                    and RISK_RANK[p["predicted_level"]] < RISK_RANK[p["gold_level"]])
        out["under_warning_rate"] = round(under / n_effective, 3)  # 漏警：pred 低于 gold（安全关键）
    return out


def compute_metrics(predictions: list[dict]) -> dict:
    metrics: dict = {"by_dataset_method": {}, "intval_by_seed": {}}
    for ds_id in sorted(set(p["dataset_id"] for p in predictions)):
        semantics = {"layer1": "rejection", "negval": "negative_control"}.get(ds_id, "graded")
        metrics["by_dataset_method"][ds_id] = {}
        for method in METHODS:
            plist = [p for p in predictions if p["dataset_id"] == ds_id and p["baseline_method"] == method]
            if plist:
                metrics["by_dataset_method"][ds_id][method] = score_group(plist, semantics)
    # intval 逐 seed（审查员验收点 ③）
    for seed in SEEDS:
        rows = {}
        for method in METHODS:
            plist = [p for p in predictions if p["dataset_id"] == "intval"
                     and p["baseline_method"] == method and p["seed"] == seed]
            if plist:
                rows[method] = score_group(plist, "graded")
        if rows:
            metrics["intval_by_seed"][str(seed)] = rows
    return metrics


def main(dry_run: bool, full: bool, smoke: bool, workers: int, resume: bool,
         methods: list[str] | None = None, allow_stale_index: bool = False,
         out: str | None = None) -> int:
    # 复现运行绝不能截断冻结的基线文件：outputs/baseline_predictions.jsonl 是 10,835 行
    # 的交付证据且被 gitignore（无版本可恢复）。默认路径只允许 --resume 追加；
    # 全新运行必须用 --out 指向独立文件（verification D13）。
    out_path = (ROOT / out).resolve() if out else OUTPUT
    if out_path == OUTPUT and out_path.exists() and not resume:
        print("[FATAL] refusing to truncate frozen outputs/baseline_predictions.jsonl "
              "(10,835 delivered predictions, gitignored); pass --out <new-path> for a fresh run "
              "or --resume to append")
        return 2
    print(f"[out] {out_path}")
    if not check_freshness(allow_stale_index=allow_stale_index):
        print("[FATAL] freshness check failed — rebuild index, revert rules.yaml, or pass --allow-stale-index")
        return 1
    print("[note] OSF preregistration skipped per author decision 2026-10-08; limitation disclosed in paper")

    datasets = load_datasets()
    if dry_run:
        targets = [("intval", datasets["intval"][:2])]
    elif smoke:
        targets = [(d, datasets[d][:2]) for d in ["intval", "negval", "layer1", "inscope"]]
    else:
        targets = [("intval", datasets["intval"]), ("negval", datasets["negval"]),
                   ("layer1", datasets["layer1"]), ("inscope", datasets["inscope"])]
    active_methods = [m for m in METHODS if not methods or m in methods]
    n_total = sum(len(c) for _, c in targets) * len(active_methods) * len(SEEDS)
    print(f"[plan] datasets={[(d, len(c)) for d, c in targets]} methods={active_methods} seeds={len(SEEDS)} "
          f"→ {n_total} predictions, workers={workers}")

    # 共享对象（线程只读共享）
    from mingmu_agent.evidence_store import EvidenceStore
    from mingmu_agent.llm_client import DualLLMClient, LLMClient
    from mingmu_agent.lightrag_adapter import LightRAGAdapter
    from mingmu_agent.safety_agent import SafetyAgent, SafetyAgentConfig
    llm = DualLLMClient.from_env()
    store = EvidenceStore()
    adapter = LightRAGAdapter(working_dir=str(ROOT / "data/processed/lightrag_index"))
    # v2.4：全系统接入真实 LightRAG adapter（此前 lightrag=None 使 KG 检索被静默跳过，
    # 见 docs/PROJECT_VS_PAPER_AUDIT.md §2.1）；索引不可用即中止，绝不静默退回无 KG 模式
    if not getattr(adapter, "available", False):
        print("[FATAL] LightRAG index unavailable — KG-integrated re-run refuses to run KG-less")
        return 1
    print(f"[kg] LightRAG adapter available=True, kg_evidence_quota="
          f"{SafetyAgentConfig.kg_evidence_quota}")
    agent = SafetyAgent(lightrag=adapter, llm_client=llm,
                        config=SafetyAgentConfig(use_lightrag=True, use_llm_arbiter=True, tiered_arbiter=True, kg_cache_path=str(ROOT / "data/processed/kg_query_cache.jsonl")))
    shared = {"llm": llm, "agent": agent, "store": store, "adapter": adapter}

    # 断点续跑
    done_keys: set[tuple] = set()
    mode = "a" if resume and out_path.exists() else "w"
    if resume and out_path.exists():
        for l in out_path.read_text(encoding="utf-8").splitlines():
            try:
                p = json.loads(l)
                done_keys.add((p["dataset_id"], p["case_id"], p["baseline_method"], p["seed"]))
            except Exception:  # noqa: BLE001
                pass
        print(f"[resume] {len(done_keys)} existing predictions loaded")

    tasks = []
    for ds_id, ds_cases in targets:
        for case in ds_cases:
            for method in active_methods:
                for seed in SEEDS:
                    key = (ds_id, case.get("case_id") or case.get("item_id"), method, seed)
                    if key not in done_keys:
                        tasks.append((case, ds_id, method, seed))
    print(f"[run] {len(tasks)} tasks to execute")

    fh = out_path.open(mode, encoding="utf-8")
    lock = threading.Lock()
    n_done = 0
    t_start = time.time()

    def worker(t: tuple) -> dict:
        case, ds_id, method, seed = t
        return run_one(case, ds_id, method, seed, shared)

    with ThreadPoolExecutor(max_workers=workers) as ex:
        futures = [ex.submit(worker, t) for t in tasks]
        for fut in as_completed(futures):
            try:
                p = fut.result()
            except Exception as e:  # noqa: BLE001
                print(f"[worker-fatal] {e}")
                continue
            with lock:
                fh.write(json.dumps(p, ensure_ascii=False) + "\n")
                fh.flush()
                n_done += 1
                if n_done % 100 == 0:
                    rate = n_done / max(time.time() - t_start, 1)
                    eta = (len(tasks) - n_done) / max(rate, 0.01) / 60
                    print(f"  [{n_done}/{len(tasks)}] {rate:.1f}/s, ETA {eta:.0f} min")
    fh.close()

    # 重读 + 指标
    preds = _read(out_path)
    metrics = compute_metrics(preds)
    metrics["config"] = {
        "seeds": SEEDS, "workers": workers, "methods": METHODS,
        "datasets": {d: len(c) for d, c in targets},
        "rules_sha256": hashlib.sha256((ROOT / "configs/rules.yaml").read_bytes()).hexdigest()[:16],
        "system_version": "mingmu-screening v2.4 (KG-integrated retrieval + arbiter escalation floor)",
        "index_stale": True,
        "allow_stale_index": allow_stale_index,
        "kg_integration": "v2.4 quota merge (kg_evidence_quota=2, store over-fetch top_k+quota)",
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "osf_preregistration": "skipped_per_author_decision_2026-10-08",
        "predictions_path": str(out_path),
    }
    metrics_path = (ROOT / "outputs/phase5_metrics.json") if out_path == OUTPUT else out_path.with_name("phase5_metrics.json")
    metrics_path.write_text(
        json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n[metrics] by_dataset_method:")
    for ds, mm in metrics["by_dataset_method"].items():
        for m, s in mm.items():
            key_metrics = {k: v for k, v in s.items() if k in
                           ("n", "accuracy", "high_sensitivity", "unknown_rate", "false_low",
                            "false_specific", "specificity", "false_positive_rate", "under_warning_rate", "error_rate")}
            print(f"  {ds:8s} {m:12s} {key_metrics}")
    print(f"\n[OVERALL] {'DRY-RUN/SMOKE' if (dry_run or smoke) else 'FULL'} COMPLETE — {len(preds)} predictions total")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--smoke", action="store_true", help="每数据集前 2 例冒烟")
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--methods", type=str, default="", help="逗号分隔，如 naive_rag；空=全部")
    ap.add_argument("--allow-stale-index", action="store_true",
                    help="显式允许在索引落后于 rules.yaml 时评估（论文 limitation 披露）")
    ap.add_argument("--out", type=str, default="",
                    help="独立输出路径；fresh run 必须指定（禁止覆盖冻结的 outputs/baseline_predictions.jsonl）")
    a = ap.parse_args()
    sys.exit(main(dry_run=a.dry_run, full=a.full, smoke=a.smoke, workers=a.workers, resume=a.resume,
                  methods=[m.strip() for m in a.methods.split(',') if m.strip()] or None,
                  allow_stale_index=a.allow_stale_index,
                  out=a.out or None))
