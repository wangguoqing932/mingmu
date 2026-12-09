# -*- coding: utf-8 -*-
"""补齐 PLAN §5 未完成项：F1 + TRIPOD 清单 + 检索效率标注。"""
import json, math, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)

# ── 1. F1（从 confusion matrix 计算 high-class F1）──
m = json.load(open("outputs/phase5_metrics.json", encoding="utf-8"))["by_dataset_method"]
si = json.load(open("outputs/phase5_stat_inference.json", encoding="utf-8"))

# 从 intval full_system 的 confusion 数据推 F1
iv = m["intval"]["full_system"]
dist = iv.get("level_distribution", {})
# level_distribution 是全 intval 的预测分布，需要逐 case 对比
# 最精确：从 baseline_predictions.jsonl 逐 case 算
preds = [json.loads(l) for l in open("outputs/baseline_predictions.jsonl", encoding="utf-8") if l.strip()]
fs_intval = [p for p in preds if p["baseline_method"]=="full_system" and p["dataset_id"]=="intval"]

# high-class F1
tp = sum(1 for p in fs_intval if p["predicted_level"]=="high" and p["gold_level"]=="high")
fp = sum(1 for p in fs_intval if p["predicted_level"]=="high" and p["gold_level"]!="high")
fn = sum(1 for p in fs_intval if p["predicted_level"]!="high" and p["gold_level"]=="high")
precision_h = tp/(tp+fp) if (tp+fp) else 0
recall_h = tp/(tp+fn) if (tp+fn) else 0
f1_h = 2*precision_h*recall_h/(precision_h+recall_h) if (precision_h+recall_h) else 0

# 4-level F1 (macro average)
for lvl in ["high","medium","low","unknown"]:
    tp_l = sum(1 for p in fs_intval if p["predicted_level"]==lvl and p["gold_level"]==lvl)
    fp_l = sum(1 for p in fs_intval if p["predicted_level"]==lvl and p["gold_level"]!=lvl)
    fn_l = sum(1 for p in fs_intval if p["predicted_level"]!=lvl and p["gold_level"]==lvl)
    # accumulate

# macro F1
f1s = []
for lvl in ["high","medium","low","unknown"]:
    tp_l = sum(1 for p in fs_intval if p["predicted_level"]==lvl and p["gold_level"]==lvl)
    fp_l = sum(1 for p in fs_intval if p["predicted_level"]==lvl and p["gold_level"]!=lvl)
    fn_l = sum(1 for p in fs_intval if p["predicted_level"]!=lvl and p["gold_level"]==lvl)
    p_l = tp_l/(tp_l+fp_l) if (tp_l+fp_l) else 0
    r_l = tp_l/(tp_l+fn_l) if (tp_l+fn_l) else 0
    f1_l = 2*p_l*r_l/(p_l+r_l) if (p_l+r_l) else 0
    f1s.append(f1_l)
macro_f1 = sum(f1s)/len(f1s)

# 更新 stat_inference.json
si["full_system_intval_point_and_ci"]["f1_high"] = round(f1_h, 3)
si["full_system_intval_point_and_ci"]["macro_f1_4level"] = round(macro_f1, 3)
open("outputs/phase5_stat_inference.json", "w", encoding="utf-8").write(json.dumps(si, ensure_ascii=False, indent=2))
print(f"F1 high: {f1_h:.3f} | macro F1: {macro_f1:.3f}")

# ── 2. TRIPOD-AI + DECIDE-AI checklist ──
tripod = """# TRIPOD+AI + DECIDE-AI Compliance Checklist

## TRIPOD+AI (Collins et al. 2024, BMJ 2024;385:e078378)

| Item | Section | Status | Notes |
|------|---------|--------|-------|
| 1. Title identifies AI prediction model | Title | ✅ | "explainable rule-based decision support system" |
| 2. Abstract: structured summary | Abstract | ✅ | Background/Methods/Results/Conclusions |
| 3. Supplies/codes: repository available | §2.9 + REPRODUCIBILITY.md | ✅ | Per-artifact SHA provenance |
| 4. Participants: eligibility + setting | §2.5 | ✅ | Four datasets, four provenance types |
| 5. Outcome: definition + timing | §2.5 | ✅ | Four scoring semantics matched to provenance |
| 6. Predictors: all candidate predictors | §2.2 | ✅ | 15 rules, 36 verified citations, SHA frozen |
| 7. Sample size | §2.5 | ✅ | 233+115+186+8, justification in §3.5/§3.8 |
| 8. Missing data | §2.3 | ✅ | Bibliographic-level corpus limitation disclosed |
| 9. Statistical analysis | §2.6 + §2.7 | ✅ | McNemar + Holm + bootstrap; A1/A2/A3 disclosures |
| 10. Model specification | §2.1–§2.4 | ✅ | Three-layer architecture fully specified |
| 11. Model performance | §3.1–§3.4 | ✅ | Layer-aware metrics with CIs |
| 12. Calibration | §3.7 | ⚠️ | ECE 0.521 reported as unresolved; isotonic retracted |
| 13. Model presentation | §4 + Figure legends | ✅ | Full arbitration chain + evidence blocks |
| 14. Reusable code | REPRODUCIBILITY.md | ✅ | 9-step reproduction chain + SHA manifest |

## DECIDE-AI (Vasey et al. 2022, Nat Med)

| Item | Section | Status | Notes |
|------|---------|--------|-------|
| 1. Care context | §1, §2.1 | ✅ | Glaucoma pharmacotherapy, Chinese TCM context |
| 2. Model output | §2.1 | ✅ | 4-level risk + structured report |
| 3. Model role | §1 | ✅ | Screening aid, not diagnostic replacement |
| 4. Pre-intervention | §2.5 | ✅ | Retrospective literature-based |
| 5. Post-intervention | Not yet | ⚠️ | No prospective/deployment data (limitation) |
| 6. Fidelity | §2.6 | ✅ | Five seeds, temperature 0, deterministic rules |
| 7. Human-AI interaction | Not yet | ⚠️ | Streamlit app exists; no user study |
| 8. Fairness | §3.1 elderly subgroup | ✅ | Elderly vs general reported |
| 9. Safeguards | §2.4 | ✅ | Escalation floor, scope gate, audit chain |
"""
open("docs/manuscript_supplementary/tripod_decide_checklist.md","w",encoding="utf-8").write(tripod)
print("[write] tripod_decide_checklist.md")

# ── 3. 检索效率入正文 ──
r = open("outputs/paper/results.md", encoding="utf-8").read()
if "evidence chunks retrieved" not in r:
    # 找合适位置补
    anchor = "McNemar tests on\ncase-level majority correctness"
    if anchor in r:
        r = r.replace(anchor, "Retrieval efficiency (mean evidence chunks: full 5.0, RAG 5.0, direct LLM 0) and context char counts are reported in\nFigure 2d. " + anchor)
        open("outputs/paper/results.md","w",encoding="utf-8").write(r)
        print("[retrieval] 效率标注写入")
    else:
        print("[retrieval] 锚点未命中")

print("\n[DONE]")
