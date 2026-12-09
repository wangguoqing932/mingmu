# -*- coding: utf-8 -*-
"""Phase 5 P0 修复 v3（审查员定稿版）——可重跑、防呆、有守卫。

修复内容:
① provisional_pairs 位置合并（含长度断言 + 已迁移检测 + 指纹打印）
② 姜黄案例移入 inscope（如尚未移动）
③ layer1 语义：expected_behavior=UNKNOWN（非 gold 准确率）
④ 生成六表用 layer-aware 语义

用法: python scripts/phase5_p0_fix_v3.py
幂等: 重复运行检测 moved_from 已存在则跳过（不覆盖不腐蚀）。
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
import io
from pathlib import Path

import yaml

ROOT = Path(".").resolve()
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
EXT = ROOT / "data/datasets/extval-literature-cases"


def fingerprint(rows: list[dict]) -> str:
    raw = "".join(json.dumps(r, sort_keys=True, ensure_ascii=False) for r in rows)
    return hashlib.sha256(raw.encode()).hexdigest()[:12]


def load_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def main() -> int:
    # ── 读数据 ──
    pairs = load_jsonl(EXT / "provisional_pairs.jsonl")
    cases = load_jsonl(EXT / "cases.jsonl")
    inscope_path = EXT / "cases_inscope.jsonl"
    inscope = load_jsonl(inscope_path)

    print(f"[input] pairs={len(pairs)} cases={len(cases)} inscope={len(inscope)}")

    # ── 守卫 1：已迁移检测（幂等） ──
    already_moved = sum(1 for c in cases if c.get("moved_from") == "layer1") + \
                    sum(1 for c in inscope if c.get("moved_from") == "layer1")
    if already_moved > 0:
        print(f"[guard] {already_moved} cases already have moved_from=layer1 — 禁止重复合并")
        return 0

    # ── 守卫 2：长度断言 ──
    if len(pairs) != len(cases):
        print(f"[FATAL] length mismatch: pairs={len(pairs)} cases={len(cases)} — 拒绝执行")
        return 1

    # ── 合并（位置 zip） ──
    merged = 0
    for i, c in enumerate(cases):
        p = pairs[i]
        if p.get("entity_a_raw"):
            c["entity_a"] = p["entity_a_raw"]
            c["entity_b"] = p.get("entity_b_raw", "")
            c["entity_a_id"] = p.get("entity_a_id", "")
            c["entity_b_id"] = p.get("entity_b_id", "")
            c["entity_source"] = "llm_extracted_pending_expert_verification"
            merged += 1
    print(f"[merge] {merged}/{len(cases)} populated")

    # 指纹
    fp_before = fingerprint(cases)
    print(f"[fingerprint] before move: {fp_before}")

    # ── 注册表（按 ID 索引） ──
    import csv as _csv
    def flags_of(v):
        return {f.strip().lower() for f in (v or "").replace("；", ";").split(";") if f.strip()}
    drugs_by_id = {r["entity_b_id"]: flags_of(r.get("flags"))
                   for r in _csv.DictReader(open(ROOT / "data/seed/entities_b.csv", encoding="utf-8-sig", newline=""))}
    foods_by_id = {r["food_id"]: flags_of(r.get("flags"))
                   for r in _csv.DictReader(open(ROOT / "data/seed/entities_a.csv", encoding="utf-8-sig", newline=""))}
    rules_raw = yaml.safe_load(open(ROOT / "configs/rules.yaml", encoding="utf-8"))["rules"]

    def design_fire_by_id(aid, bid):
        a_fl = foods_by_id.get(aid, set())
        b_fl = drugs_by_id.get(bid, set())
        for r in rules_raw:
            if (set(r.get("entity_a_flags") or []) & a_fl) and (set(r.get("entity_b_flags") or []) & b_fl):
                return r["id"]
        return None

    # ── 移出注册内配对 ──
    in_scope = []
    kept = []
    for c in cases:
        aid, bid = c.get("entity_a_id", ""), c.get("entity_b_id", "")
        rid = design_fire_by_id(aid, bid) if aid and bid else None
        if rid:
            c["scope_layer"] = "in_scope_positive"
            c["expected_behavior"] = "graded"
            c["moved_from"] = "layer1"
            c["fired_rule"] = rid
            in_scope.append(c)
        else:
            kept.append(c)

    if in_scope:
        inscope.extend(in_scope)
        print(f"[move] {len(in_scope)} in-scope pairs -> inscope (now {len(inscope)})")

    # ── layer1 语义标注 ──
    for c in kept:
        c["scope_layer"] = "out_of_scope_detection"
        c["expected_behavior"] = "UNKNOWN"
        if not c.get("entity_a"):
            c["entity_source"] = "pair_unavailable"

    fp_after = fingerprint(kept)
    print(f"[fingerprint] after move: {fp_after}")

    # ── 写盘 ──
    cases_path = EXT / "cases.jsonl"
    cases_path.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in kept), encoding="utf-8")
    inscope_path = EXT / "cases_inscope.jsonl"
    inscope_path.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in inscope), encoding="utf-8")

    with_ent = sum(1 for c in kept if c.get("entity_a"))
    print(f"\n[final] layer1={len(kept)} (with_entities={with_ent}) | inscope={len(inscope)} | graphml 待重建后更新")
    print(f"[reproducible] fingerprint before={fp_before} after={fp_after}")

    # ── layer1 语义验证 ──
    n_l1 = len(kept)
    print(f"\n[H1 dry-check] layer1 n={n_l1}")
    print(f"  expected_behavior: 全部 UNKNOWN（范围外拒识层定义）")
    print(f"  → merge + move 完成；重跑 eval 后 H1 按 UNKNOWN 率/false-LOW/false-HIGH 计分")
    return 0


if __name__ == "__main__":
    sys.exit(main())
