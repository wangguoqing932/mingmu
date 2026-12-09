# -*- coding: utf-8 -*-
"""inscope-31 基线对比表（作者格式：F1/sens/spec/κ/McNemar）。"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def kappa(pred, gold):
    n = len(gold)
    po = sum(1 for p, g in zip(pred, gold) if p == g) / n
    pl, gl = Counter(pred), Counter(gold)
    pe = sum(pl[c] * gl[c] for c in set(pred) | set(gold)) / (n * n)
    return 1.0 if pe >= 1 and po == pe else ((po - pe) / (1 - pe) if pe < 1 else 0.0)


def metrics(rows):
    rows = [r for r in rows if r.get("gold_level") in ("high", "medium", "low", "unknown")
            and r.get("predicted_level") in ("high", "medium", "low", "unknown")]
    gold = [r["gold_level"] for r in rows]
    pred = [r["predicted_level"] for r in rows]
    n = len(rows)
    tp = sum(1 for p, g in zip(pred, gold) if p == "high" and g == "high")
    fn = sum(1 for p, g in zip(pred, gold) if p != "high" and g == "high")
    tn = sum(1 for p, g in zip(pred, gold) if p != "high" and g != "high")
    fp = sum(1 for p, g in zip(pred, gold) if p == "high" and g != "high")
    sens = tp / (tp + fn) if tp + fn else None
    spec = tn / (tn + fp) if tn + fp else None
    prec = tp / (tp + fp) if tp + fp else None
    f1h = 2 * prec * sens / (prec + sens) if prec and sens else None
    f1s = []
    for c in ("high", "medium", "low", "unknown"):
        tcp = sum(1 for p, g in zip(pred, gold) if p == c and g == c)
        tfp = sum(1 for p, g in zip(pred, gold) if p == c and g != c)
        tfn = sum(1 for p, g in zip(pred, gold) if p != c and g == c)
        pr = tcp / (tcp + tfp) if tcp + tfp else 0
        rc = tcp / (tcp + tfn) if tcp + tfn else 0
        f1s.append(2 * pr * rc / (pr + rc) if pr + rc else 0)
    return dict(n=n, acc=sum(1 for p, g in zip(pred, gold) if p == g) / n,
                f1_high=f1h, macro_f1=sum(f1s) / 4, sens=sens, spec=spec,
                kappa=kappa(pred, gold))


def mcnemar(fs_rows, bl_rows):
    """seed-42 配对：fs 独对 vs bl 独对，二项精确检验。"""
    fs = {r["case_id"]: r for r in fs_rows if r["seed"] == 42}
    bl = {r["case_id"]: r for r in bl_rows if r["seed"] == 42}
    only_fs = only_bl = 0
    for cid in fs:
        if cid not in bl:
            continue
        fc = fs[cid]["predicted_level"] == fs[cid]["gold_level"]
        bc = bl[cid]["predicted_level"] == bl[cid]["gold_level"]
        if fc and not bc:
            only_fs += 1
        elif bc and not fc:
            only_bl += 1
    n = only_fs + only_bl
    from math import comb
    if n == 0:
        return only_fs, only_bl, 1.0
    p = sum(comb(n, k) for k in range(0, min(only_fs, only_bl) + 1)) / 2 ** n * 2
    return only_fs, only_bl, min(p, 1.0)


def fmt(x):
    return f"{x:.3f}" if isinstance(x, (int, float)) else "  —"


def main() -> int:
    rows = [json.loads(l) for l in (ROOT / "outputs/inscope31_baselines.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    v23 = json.loads((ROOT / "outputs/writer/inscope_v23_final.json").read_text(encoding="utf-8"))

    by_m = {}
    for r in rows:
        by_m.setdefault(r["baseline_method"], []).append(r)

    # full_system v2.3（n=31 单跑）转同一布局
    fs_rows = [{"case_id": c["case_id"], "seed": 42,
                "gold_level": c["gold"], "predicted_level": c["pred"]}
               for c in v23["per_case"]]

    print("=== inscope 31 例（v2.3 文献病例集）===")
    print(f"{'方法':14s} {'n':>4s} {'acc':>6s} {'F1_high':>8s} {'macroF1':>8s} {'sens(high)':>10s} {'spec(high)':>10s} {'κ':>6s} {'McNemar vs full':>16s}")
    order = ["full_system", "rule_only", "rule_kg", "lightrag", "pure_llm", "naive_rag"]
    for m in order:
        rows_m = fs_rows if m == "full_system" else by_m.get(m, [])
        mm = metrics(rows_m)
        if mm is None or mm["n"] == 0:
            print(f"{m:14s}    0        —        —        —          —          —      —")
            continue
        if m == "full_system":
            note = "—"
        else:
            _, _, p = mcnemar(fs_rows, rows_m)
            note = f"p={p:.3g}"
        print(f"{m:14s} {mm['n']:4d} {fmt(mm['acc'])} {fmt(mm['f1_high']):>8s} {fmt(mm['macro_f1']):>8s} "
              f"{fmt(mm['sens']):>10s} {fmt(mm['spec']):>10s} {fmt(mm['kappa']):>6s} {note:>16s}")

    # 分布检查（帮助解释 naive_rag/lightrag 行为）
    print("\n预测分布:")
    for m in order:
        rows_m = fs_rows if m == "full_system" else by_m.get(m, [])
        if not rows_m:
            continue
        lv = Counter(r["predicted_level"] for r in rows_m)
        print(f"  {m:12s} {dict(lv)}")
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
