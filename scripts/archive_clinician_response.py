# -*- coding: utf-8 -*-
"""归档临床医师 v3 问卷回传（通用版，2026-10-22）。

用法：
  python scripts/archive_clinician_response.py --name "B" --received 2026-10-22 --raw 回传_B.txt
raw 文件格式（作者从微信/剪贴板粘贴的纯文本）：
  【明目问卷答案】答题人:X
  — 第一部分 临床建议 —
  1. 建议:B 系统判级:medium 认同:认同 [备注: ...]
  ...
  — 第二部分 病例分级 —
  1. <标题前缀>… 判级:B
校验：P1 系统判级逐条一致；P2 标题前缀匹配 expert_questionnaire_final.json。
产出：data/expert_consult_responses/clinician_NNN_<name>_<date>.json
"""
from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEVEL_OF_ADVICE = {"A": "high", "B": "medium", "C": "low", "D": "unknown"}


def parse_raw(raw: str) -> tuple[list, list]:
    p1_lines, p2_lines, mode = [], [], None
    for line in raw.splitlines():
        s = line.strip()
        if not s:
            continue
        if "第一部分" in s:
            mode = "p1"
            continue
        if "第二部分" in s:
            mode = "p2"
            continue
        if s.startswith("【") or s.startswith("答题人"):
            continue
        if mode == "p1" and re.match(r"\d+\.", s):
            p1_lines.append(s)
        elif mode == "p2" and re.match(r"\d+\.", s):
            p2_lines.append(s)
    return p1_lines, p2_lines


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True, help="答题人标识")
    ap.add_argument("--received", required=True, help="回传日期 YYYY-MM-DD")
    ap.add_argument("--raw", required=True, help="粘贴的纯文本文件路径")
    a = ap.parse_args()

    raw = Path(a.raw).read_text(encoding="utf-8")
    q = json.loads((ROOT / "data/expert_questionnaire_final.json").read_text(encoding="utf-8"))
    p1_items, p2_items = q["p1"]["items"], q["p2"]["items"]
    gold = q["p2_gold_hidden"]
    g_of = {}
    g_of.update(gold.get("literature", {}))
    g_of.update(gold.get("rule_derived", {}))

    p1_lines, p2_lines = parse_raw(raw)
    assert len(p1_lines) == 20, f"P1 应 20 行，得 {len(p1_lines)}"
    assert len(p2_lines) == 12, f"P2 应 12 行，得 {len(p2_lines)}"

    p1 = []
    for line in p1_lines:
        m = re.match(r"(\d+)\. 建议:([ABCD]) 系统判级:(\w+) 认同:(.+)$", line)
        assert m, f"P1 无法解析: {line}"
        idx, adv, lvl, rest = int(m.group(1)), m.group(2), m.group(3), m.group(4).strip()
        it = p1_items[idx - 1]
        assert it["system_level"] == lvl, f"P1 #{idx} 判级不符"
        note = ""
        if "备注:" in rest:
            agree, note = [x.strip() for x in rest.split("备注:", 1)]
        else:
            agree = rest
        p1.append({"q": idx, "qid": it["id"], "advice": adv, "system_level": lvl,
                   "agree": None if agree == "-" else agree, "note": note})

    p2 = []
    for line in p2_lines:
        m = re.match(r"(\d+)\. (.+?)…?\s*判级:([ABCD])$", line)
        assert m, f"P2 无法解析: {line}"
        idx, head, grade = int(m.group(1)), m.group(2).rstrip("… ").strip(), m.group(3)
        it = p2_items[idx - 1]
        assert head[:8] in it["title"] or it["title"][:8].replace(" ", "") in head.replace(" ", ""),             f"P2 #{idx} 标题不匹配: {head} vs {it['title'][:30]}"
        p2.append({"q": idx, "qid": it["case_id"], "kind": it["kind"],
                   "title_head": it["title"][:30], "grade": grade,
                   "gold": g_of.get(it["case_id"])})

    existing = sorted(x.name for x in
                      (ROOT / "data/expert_consult_responses").glob("clinician_*.json"))
    seq = len(existing) + 1
    out = {
        "instrument": "mingmu_clinician_v3",
        "clinician": {"name": a.name, "role": "临床医师"},
        "provenance": f"作者纯文本回传（{a.received}），脚本按题目顺序回配 qid，"
                      "P1 校验系统判级一致、P2 校验标题前缀；认同'-'=未点开系统建议",
        "received_date": a.received,
        "part1": p1,
        "part2": p2,
        "summary": {
            "p1_advice_dist": dict(Counter(r["advice"] for r in p1)),
            "p1_exact_agreement": f"{sum(1 for r in p1 if LEVEL_OF_ADVICE[r['advice']] == r['system_level'])}/20",
            "p1_revealed": f"{sum(1 for r in p1 if r['agree'] is not None)}/20",
            "p1_agree_dist": dict(Counter(r["agree"] for r in p1 if r["agree"])),
            "p1_notes": [f"#{r['q']} {r['note']}" for r in p1 if r["note"]],
            "p2_grade_dist": dict(Counter(r["grade"] for r in p2)),
            "p2_exact_vs_gold": f"{sum(1 for r in p2 if LEVEL_OF_ADVICE[r['grade']] == r['gold'])}/12",
        },
    }
    outp = ROOT / "data/expert_consult_responses" / f"clinician_{seq:03d}_{a.name}_{a.received}.json"
    outp.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    s = out["summary"]
    print(f"存档 {outp.name}")
    print(f"P1: 建议分布 {s['p1_advice_dist']} | 完全一致 {s['p1_exact_agreement']} | "
          f"点开 {s['p1_revealed']} | 认同 {s['p1_agree_dist']}")
    for n in s["p1_notes"]:
        print(f"  备注 {n}")
    print(f"P2: 判级分布 {s['p2_grade_dist']} | vs gold 完全一致 {s['p2_exact_vs_gold']}")
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
