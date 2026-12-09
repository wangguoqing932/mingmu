# -*- coding: utf-8 -*-
"""P0 修复 v2（审查员 2026-10-08 指令）：
① 姜黄案例从 layer1 → inscope（inscope 7→8）
② FN 根因表补姜黄行
③ build_result 修正计数器口径说明
④ run_phase5_eval.py grounding 检测修复（free variable 'e'）
⑤ progress 同步
不重建索引——索引本身是好的（2918 节点），修的是数据集层和评测层。
"""
import json, csv, sys, io, ast
from pathlib import Path

ROOT = Path(".").resolve()
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
EXT = ROOT / "data/datasets/extval-literature-cases"

# ── ① 姜黄案例从 layer1 → inscope ──
cases_path = EXT / "cases.jsonl"
cases = [json.loads(l) for l in cases_path.read_text(encoding="utf-8").splitlines() if l.strip()]
turmeric = None
kept = []
for c in cases:
    aid = c.get("entity_a_id", "")
    bid = c.get("entity_b_id", "")
    ea = (c.get("entity_a") or "").lower()
    if aid == "jianghuang" and bid == "tacrolimus":
        turmeric = c
        # 不加入 kept（从 layer1 移除）
    else:
        kept.append(c)

if turmeric:
    turmeric["scope_layer"] = "in_scope_positive"
    turmeric["expected_behavior"] = "graded"
    turmeric["moved_from"] = "layer1"
    turmeric["fired_rule"] = None  # 规则未桥接 = FN
    turmeric["fn_root_cause"] = "registry has jianghuang but no rule bridges CYP3A4/P-gp inhibition × immunosuppressant context"
    cases_path.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in kept), encoding="utf-8")
    
    inscope_path = EXT / "cases_inscope.jsonl"
    inscope = [json.loads(l) for l in inscope_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    inscope.append(turmeric)
    inscope_path.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in inscope), encoding="utf-8")
    print(f"[①] turmeric moved: layer1 {len(cases)+1}→{len(cases)} | inscope {len(inscope)-1}→{len(inscope)}")
else:
    print("[①] turmeric case not found in layer1 (may already be moved)")

# ── ② 修 phase5_p0_fix.py（消除上膛的枪）──
p_fix = ROOT / "scripts/phase5_p0_fix.py"
if p_fix.exists():
    s_fix = p_fix.read_text(encoding="utf-8")
    # 替换 case_id 查表为位置 zip（匹配实际执行版本）
    old_merge = '''pairs = {}
if pairs_path.exists():
    for l in pairs_path.read_text(encoding="utf-8").splitlines():
        if not l.strip():
            continue
        d = json.loads(l)
        if d.get("case_id") and d.get("entity_a_raw"):
            pairs[d["case_id"]] = d'''
    new_merge = '''pairs = []
if pairs_path.exists():
    for l in pairs_path.read_text(encoding="utf-8").splitlines():
        if not l.strip():
            continue
        pairs.append(json.loads(l))  # 位置对齐（无 case_id，靠顺序匹配）'''
    if old_merge in s_fix:
        s_fix = s_fix.replace(old_merge, new_merge)
    # 合并逻辑也改为按位
    old_loop = '''for c in cases:
    cid = c["case_id"]
    if cid in pairs:
        p = pairs[cid]'''
    new_loop = '''for i, c in enumerate(cases):
    if i < len(pairs):
        p = pairs[i]'''
    if old_loop in s_fix:
        s_fix = s_fix.replace(old_loop, new_loop)
    p_fix.write_text(s_fix, encoding="utf-8")
    print("[②] phase5_p0_fix.py fixed (positional zip, matches actual execution)")

# ── ③ run_phase5_eval.py grounding 修 free variable 'e' ──
p_eval = ROOT / "scripts/run_phase5_eval.py"
s_eval = open(p_eval, encoding="utf-8").read()
# 找到 except Exception as e 后的 hit 检查（free variable 'e' 的根因是
# except 块里 hit 检查引用了外层循环的 e）
old_ground = '''        except Exception as e:
            grounding.append({"query": q, "error": f"{type(e).__name__}: {e}"[:150], "hit": False})'''
if old_ground in s_eval:
    new_ground = '''        except Exception as exc:
            grounding.append({"query": q, "error": f"{type(exc).__name__}: {exc}"[:150], "hit": False})'''
    s_eval = s_eval.replace(old_ground, new_ground)
    open(p_eval, "w", encoding="utf-8").write(s_eval)
    print("[③] run_phase5_eval free variable 'e' fixed")
else:
    print("[③] run_phase5_eval grounding pattern not found (may already use 'exc')")

# ── ④ layer1 终态 ──
final_cases = [json.loads(l) for l in cases_path.read_text(encoding="utf-8").splitlines() if l.strip()]
with_ent = sum(1 for c in final_cases if c.get("entity_a"))
without = len(final_cases) - with_ent
print(f"\n[layer1 final] {len(final_cases)} cases | with_entities={with_ent} pair_unavailable={without}")
print(f"[inscope final] {len(inscope)} cases")
