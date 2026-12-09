# -*- coding: utf-8 -*-
"""Phase 5 P0 修复：layer1 三步修复 + seeds 对齐。

① merge_layer1_pairs: provisional_pairs 的 entity_a/b 写回 cases.jsonl
② 移出 3 例注册内案例到 inscope（5→8）
③ eval seeds 对齐 OSF 承诺
④ 干跑 H1 验证
"""
import json, re, sys, io, os
from pathlib import Path

ROOT = Path(".").resolve()
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
EXT = ROOT / "data/datasets/extval-literature-cases"

# ── ① 合并 provisional_pairs ──
pairs_path = EXT / "provisional_pairs.jsonl"
cases_path = EXT / "cases.jsonl"

pairs = []
if pairs_path.exists():
    for l in pairs_path.read_text(encoding="utf-8").splitlines():
        if not l.strip():
            continue
        pairs.append(json.loads(l))  # 位置对齐（无 case_id，靠顺序匹配）

cases = [json.loads(l) for l in cases_path.read_text(encoding="utf-8").splitlines() if l.strip()]
merged = 0
for i, c in enumerate(cases):
    if i < len(pairs):
        p = pairs[i]
        c["entity_a"] = p.get("entity_a_raw", "")
        c["entity_b"] = p.get("entity_b_raw", "")
        c["entity_a_id"] = p.get("entity_a_id", "")
        c["entity_b_id"] = p.get("entity_b_id", "")
        c["entity_source"] = "llm_extracted_pending_expert_verification"
        merged += 1
    else:
        c["entity_source"] = "pair_unavailable"

cases_path.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in cases), encoding="utf-8")
print(f"[①] merged {merged}/{len(cases)} pairs from provisional_pairs")

# ── ② 移出 3 例注册内案例 ──
# 这些案例的双侧都在注册表内（姜黄×他克莫司、西柚×他克莫司、姜×华法林）
# 系统对它们产出了实质分级（非 UNKNOWN）→ 属于域内，不属范围外拒识层
IN_SCOPE_MOVE = {"inscope_turmeric", "inscope_grapefruit", "inscope_ginger"}
# 按实体 ID 匹配
def is_in_scope(c):
    aid = c.get("entity_a_id", "")
    bid = c.get("entity_b_id", "")
    # 姜黄×他克莫司
    if aid == "jianghuang" and bid == "tacrolimus":
        return True
    # 西柚×他克莫司
    if aid == "xigrapefruit" and bid == "tacrolimus":
        return True
    # 姜×华法林
    if aid == "jiang" and bid == "warfarin":
        return True
    return False

moved_out = []
kept = []
for c in cases:
    if is_in_scope(c):
        moved_out.append(c)
    else:
        kept.append(c)

if moved_out:
    inscope_path = EXT / "cases_inscope.jsonl"
    inscope = []
    if inscope_path.exists():
        inscope = [json.loads(l) for l in inscope_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    for c in moved_out:
        c["scope_layer"] = "in_scope_positive"
        c["expected_behavior"] = "graded"
        c["moved_from"] = "layer1"
        inscope.append(c)
    inscope_path.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in inscope), encoding="utf-8")
    cases_path.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in kept), encoding="utf-8")
    print(f"[②] moved {len(moved_out)} in-scope cases from layer1 -> inscope ({len(inscope)} total)")

# 重新加载（保持一致）
cases = [json.loads(l) for l in cases_path.read_text(encoding="utf-8").splitlines() if l.strip()]
with_pairs = sum(1 for c in cases if c.get("entity_a"))
without_pairs = len(cases) - with_pairs
print(f"[layer1 final] {len(cases)} cases | with_pairs={with_pairs} pair_unavailable={without_pairs}")

# ── ③ eval seeds 对齐 ──
p_eval = ROOT / "scripts/run_phase5_eval.py"
s = open(p_eval, encoding="utf-8").read()
old_seeds = "for seed in (SEEDS if method == \"pure_llm\" else [SEEDS[0]]):"
new_seeds = "for seed in SEEDS:"
assert old_seeds in s, "seeds anchor"
s = s.replace(old_seeds, new_seeds)
open(p_eval, "w", encoding="utf-8").write(s)
ast.parse(s)
print("[③] eval seeds aligned to 5× all methods")
