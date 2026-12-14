# -*- coding: utf-8 -*-
"""生成 executor→writer 交接门要求的 figure source data（outputs/figures/source_data/figure{1-5}_*.csv）。

图契约: outputs/figures/contracts/figure{1-5}_*.yaml（schema 结构不可改，值填真实数据）
  figure1_architecture     — 五组件分层表（component/layer/inputs/outputs/source_code_file）
  figure2_performance      — method×dataset×seed 逐行指标（sensitivity_high/specificity_high/f1_high/exact_4_level_accuracy）
  figure3_expert_agreement — 专家标注逐条（F4 Branch B：专家数据未收，header-only + 待填说明）
  figure3_demo_case        — 旗舰案例解剖（规则/机制/证据块，证据块由 EvidenceStore 确定性重建）
  figure4_reasoning_trace  — 同案例逐层推理轨迹（rule_engine/lightrag_kg/llm_arbiter 输入输出）

用法: python scripts/generate_figure_source_data.py（在 run_phase5_eval --full 完成后运行）
幂等: 确定性输入 → 重复运行字节一致（F4 幂等证明对象）。
"""
from __future__ import annotations

import csv
import json
import sys
import io
from collections import defaultdict
from pathlib import Path

ROOT = Path(".").resolve()
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.path.insert(0, str(ROOT / "src"))
OUT = ROOT / "outputs/figures/source_data"
OUT.mkdir(parents=True, exist_ok=True)

RISK_RANK = {"unknown": 0, "low": 1, "medium": 2, "high": 3}


def w_csv(name: str, header: list[str], rows: list[list]) -> None:
    p = OUT / name
    with open(p, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)
    print(f"  {name}: {len(rows)} rows")


def _read(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def main() -> int:
    # ── figure1: 架构组件表 ──
    w_csv("figure1_architecture.csv",
          ["component", "layer", "inputs", "outputs", "source_code_file"],
          [["normalize", "deterministic",
            "entity_a/entity_b 名称（中/英/拼音 slug）",
            "注册表规范记录（EntityA/EntityB，含 flags）",
            "src/mingmu_agent/normalize.py"],
           ["rule_engine", "deterministic",
            "规范记录 + patient_factors",
            "RiskSignal 列表（rule_id/level/mechanism/建议）",
            "src/mingmu_agent/risk_rules.py + configs/rules.yaml"],
           ["evidence_store", "retrieval",
            "风险制导查询（主名+药名+类别+base_level）",
            "top-k 证据块（A×5>E×1 等级加权，去重）",
            "src/mingmu_agent/evidence_store.py"],
           ["lightrag_kg", "retrieval",
            "同一查询（hybrid 模式）",
            "知识图谱上下文（graphml 1867 节点/2342 边）",
            "src/mingmu_agent/lightrag_adapter.py"],
           ["llm_arbiter", "arbitration",
            "规则信号 + 压缩证据 + 患者因素",
            "最终分级 JSON（±1 级；v2.2 升级硬底线）",
            "src/mingmu_agent/safety_agent.py"]])

    # ── figure2: 逐 method×dataset×seed 指标 + heatmap 单元行 + 面板C聚合行 ──
    preds_path = ROOT / "outputs/baseline_predictions.jsonl"
    preds = _read(preds_path) if preds_path.exists() else []
    if not preds:
        print("[FATAL] 无 predictions——先跑 run_phase5_eval --full")
        return 1
    role_map = {"dev": "development", "intval": "internal_consistency",
                "negval": "external_negative_control", "layer1": "external_rejection_layer",
                "inscope": "external_case_series"}
    phase_map = {"dev": 1, "intval": 2, "negval": 3, "layer1": 4, "inscope": 4}
    # 仅分级语义数据集（intval+inscope）：sens 处处有定义 → forest 零过滤零标签错位；
    # layer1/negval 是拒识/阴性语义，本就不进 sensitivity 森林图（数值在 stat_inference.json）
    agg: dict = {}
    for p in preds:
        if p["dataset_id"] not in ("intval", "inscope"):
            continue
        agg.setdefault((p["baseline_method"], p["dataset_id"], p["seed"]), []).append(p)
    rows2 = []
    for (method, ds, seed), plist in sorted(agg.items()):
        lv_correct = sum(1 for p in plist if p["predicted_level"] == p["gold_level"])
        gold_high = [p for p in plist if p["gold_level"] == "high"]
        gold_nonhigh = [p for p in plist if p["gold_level"] != "high"]
        sens = sum(1 for p in gold_high if p["predicted_level"] == "high") / len(gold_high) if gold_high else ""
        spec = (sum(1 for p in gold_nonhigh if p["predicted_level"] != "high") / len(gold_nonhigh)
                if gold_nonhigh else "")
        if gold_high:
            tp = sum(1 for p in gold_high if p["predicted_level"] == "high")
            fp = sum(1 for p in gold_nonhigh if p["predicted_level"] == "high")
            fn = len(gold_high) - tp
            f1 = 2 * tp / max(2 * tp + fp + fn, 1)
        else:
            f1 = ""
        ev_mean = sum(p.get("evidence_count") or 0 for p in plist) / len(plist)
        rows2.append([method, ds, role_map[ds], phase_map[ds], seed,
                      round(sens, 3) if sens != "" else "", round(spec, 3) if spec != "" else "",
                      round(f1, 3) if f1 != "" else "", round(lv_correct / len(plist), 3),
                      round(ev_mean, 1)])

    # 渲染器约束：一份 CSV 一种粒度。panel_b（混淆矩阵）/panel_c（泛化对比）需要
    # case 级/聚合级数据，由 Writer 阶段 nature-figure 从 ablation_matrix.csv 与
    # phase5_stat_inference.json 构建；此处保持 seed 粒度供 forest + scatter。
    w_csv("figure2_performance.csv",
          ["method", "dataset_id", "dataset_role", "phase", "seed",
           "sensitivity_high", "specificity_high", "f1_high", "exact_4_level_accuracy",
           "evidence_count"],
          rows2)

    # ── figure3: 专家标注（F4 分支感知：有数据填数据，无数据 header-only+状态文件）──
    import glob
    expert_files = sorted(glob.glob(str(ROOT / "outputs/expert_review/expert_[AB]_result*.json")))
    fig3_rows = []
    for ef in expert_files:
        expert_id = "A" if "_A_" in Path(ef).name else "B"
        try:
            data = json.loads(Path(ef).read_text(encoding="utf-8"))
            for item in data.get("items", []):
                fig3_rows.append([item.get("case_id"), expert_id,
                                  item.get("expert_rating"), item.get("system_output"),
                                  item.get("expert_majority"),
                                  item.get("likert_clarity"), item.get("likert_usefulness")])
        except Exception as e:  # noqa: BLE001
            print(f"  [warn] {ef} parse failed: {e}")
    w_csv("figure3_expert_agreement.csv",
          ["case_id", "expert_id", "expert_rating", "system_output",
           "expert_majority", "likert_clarity", "likert_usefulness"],
          fig3_rows)
    status_file = OUT / "README_figure3_status.md"
    if fig3_rows:
        if status_file.exists():
            status_file.unlink()  # 数据回填后状态文件自动移除（check_content_integrity 依据）
        print(f"  figure3: {len(fig3_rows)} expert rows from {len(expert_files)} files")
    else:
        status_file.write_text(
            "# figure3 状态标记（本文件存在 = 数据未回填；回填后自动移除）\n\n"
            "EXPERT_PANEL.md 人选未锁定，expert_annotation_app.html 未发出。\n"
            "专家 JSON 回传 outputs/expert_review/expert_[AB]_result*.json 后重跑本脚本。\n",
            encoding="utf-8")

    # ── figure4/5: 旗舰案例（甘草×乙酰唑胺，glycyrrhizin 规则）确定性重建 ──
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env", override=True)
    from mingmu_agent.evidence_store import EvidenceStore
    from mingmu_agent.normalize import resolve_entity_a, resolve_entity_b
    from mingmu_agent.risk_rules import load_rules, match_rules

    demo_a, demo_b, demo_factors = "甘草", "乙酰唑胺", ["elderly_65_plus"]
    store = EvidenceStore()
    rules = load_rules()
    ea = resolve_entity_a(demo_a)
    eb = resolve_entity_b(demo_b)
    signals = match_rules(rules, ea, eb, demo_factors)
    query = " ".join([ea.primary_name, eb.generic_name, ea.category, eb.drug_class,
                      max((s.risk_level.value for s in signals), default="medium"), "interaction"])
    hits = store.retrieve(query, top_k=5,
                          entity_a_id=ea.entity_a_id, entity_b_id=eb.entity_b_id)

    rows4 = []
    for s in signals:
        for h in hits:
            rows4.append([f"demo_licorice_acetazolamide", ea.entity_a_id, eb.entity_b_id,
                          ";".join(demo_factors), s.rule_id, s.risk_level.value,
                          s.rationale[:120], h.evidence_id, h.evidence_level, h.title[:80]])
    w_csv("figure3_demo_case.csv",
          ["case_id", "entity_a_id", "entity_b_id", "patient_factors", "rule_id",
           "rule_severity", "rule_mechanism", "evidence_chunk_id", "evidence_level", "evidence_title"],
          rows4)

    # figure5: 逐层推理轨迹（从 v2.2 预测取该案例真实仲裁链；graph 层用检索统计）
    fs_demo = [p for p in preds if p["baseline_method"] == "full_system"
               and p["dataset_id"] == "intval" and "甘草" in (p.get("entity_a_display") or "")]
    demo_pred = fs_demo[0] if fs_demo else None
    rows5 = [
        ["demo_licorice_acetazolamide", 1, "rule_engine",
         f"{demo_a}+{demo_b}+factors={';'.join(demo_factors)}",
         "; ".join(f"{s.rule_id}:{s.risk_level.value}" for s in signals),
         max((s.risk_level.value for s in signals), default="low")],
        ["demo_licorice_acetazolamide", 2, "lightrag_kg",
         f"query={query[:80]}",
         f"EvidenceStore top-{len(hits)} (levels: {','.join(h.evidence_level for h in hits)})",
         f"n_evidence={len(hits)}"],
    ]
    if demo_pred:
        rows5.append(["demo_licorice_acetazolamide", 3, "llm_arbiter",
                      f"level_before_arbiter={demo_pred.get('level_before_arbiter')} conf={demo_pred.get('predicted_confidence')}",
                      f"final={demo_pred['predicted_level']} floor_triggered=N/A(见预测行 arbiter 字段)",
                      demo_pred["predicted_level"]])
    else:
        rows5.append(["demo_licorice_acetazolamide", 3, "llm_arbiter",
                      "（等待 v2.2 重跑完成后重生成）", "", ""])
    w_csv("figure4_reasoning_trace.csv",
          ["case_id", "step_id", "layer", "input", "output", "result_level"],
          rows5)

    print(f"\n[done] {len(list(OUT.glob('*.csv')))} source-data CSVs in {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
