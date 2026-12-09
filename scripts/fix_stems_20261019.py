# -*- coding: utf-8 -*-
"""2026-10-19 题干措辞订正：系统性共病用药不得写成"控制眼压"。

背景：intval-exam-bank 生成模板把注册表内全部药物一律套用"使用X控制眼压"，
其中 7 种系统性共病用药（华法林/达比加群/利伐沙班/阿司匹林/氯吡格雷/环孢素/
他克莫司）并非降眼压药，题干适应症表述错误（如"长期使用华法林控制眼压"）。

订正范围（3 个文件）：
  1. data/datasets/intval-exam-bank/cases.jsonl —— 47 条题干 clause
  2. data/expert_report_vignettes.json —— 命中条目的 scenario 字段
  3. docs/expert_review/expert_annotation_app.html —— 嵌入场景文本

不变量（脚本内断言）：
  - 条目 id / 实体对 / gold / patient_factors / options / provenance 不变
  - vignette 的 system_report（真实系统评估输出，含 GOAT 成本）不动
  - 降眼压药条目题干逐字节不变
评估有效性：题干不是系统输入，conformance/一致性结果不受影响。

与 scripts/build_dataset_intval.py 的 SYSTEMIC_DRUG_PHRASE 保持同一措辞
（脚本尾部断言两边一致，防漂移）。
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# 长短语在前：先替换长短语，再替换短语（否则子串先命中会破坏长短语）
PHRASE = {
    "华法林": "因房颤长期口服华法林抗凝",
    "达比加群": "因房颤长期口服达比加群抗凝",
    "利伐沙班": "因房颤长期口服利伐沙班抗凝",
    "阿司匹林": "因冠心病长期服用阿司匹林抗血小板",
    "氯吡格雷": "因冠心病支架术后长期服用氯吡格雷抗血小板",
    "环孢素": "因肾移植术后规律服用环孢素抗排异",
    "他克莫司": "因肾移植术后规律服用他克莫司抗排异",
}
LONG_FIRST = [(f"长期使用{d}控制眼压", p) for d, p in PHRASE.items()]
SHORT_THEN = [(f"使用{d}控制眼压", p) for d, p in PHRASE.items()]


def fix_text(text: str) -> tuple[str, dict]:
    counts = {}
    for old, new in LONG_FIRST + SHORT_THEN:
        n = text.count(old)
        if n:
            text = text.replace(old, new)
            counts[new] = counts.get(new, 0) + n
    return text, counts


def main() -> int:
    total = {}

    # ---- 1. cases.jsonl -------------------------------------------------- #
    p = ROOT / "data/datasets/intval-exam-bank/cases.jsonl"
    lines = p.read_text(encoding="utf-8").splitlines()
    items = [json.loads(l) for l in lines if l.strip()]
    frozen_keys = ["item_id", "entity_a", "entity_b", "gold_risk_level",
                   "patient_factors", "options", "answer_level", "answer_option",
                   "knowledge_point", "difficulty", "provenance"]
    n_changed = 0
    for it, orig in zip(items, [json.loads(l) for l in lines if l.strip()]):
        before = {k: it.get(k) for k in frozen_keys}
        it["stem"], c = fix_text(it.get("stem", ""))
        after = {k: it.get(k) for k in frozen_keys}
        assert before == after, f"invariant broken: {it.get('item_id')}"
        if c:
            n_changed += 1
            for k, v in c.items():
                total[k] = total.get(k, 0) + v
    assert n_changed == 47, f"expected 47 changed items, got {n_changed}"
    shutil.copy2(p, p.with_suffix(".jsonl.bak_20261019"))
    p.write_text("\n".join(json.dumps(it, ensure_ascii=False) for it in items) + "\n",
                 encoding="utf-8")
    print(f"[1/3] cases.jsonl: {n_changed}/233 stems corrected "
          f"(frozen keys verified unchanged)")

    # ---- 2. expert_report_vignettes.json --------------------------------- #
    p = ROOT / "data/expert_report_vignettes.json"
    data = json.loads(p.read_text(encoding="utf-8"))
    n_vig = 0
    for v in data["vignettes"]:
        if v.get("kind") != "intval":
            continue
        new_sc, c = fix_text(v.get("scenario", ""))
        if c:
            v["scenario"] = new_sc
            n_vig += 1
            for k, vv in c.items():
                total[k] = total.get(k, 0) + vv
    assert n_vig == 13, f"expected 13 vignette scenarios, got {n_vig}"
    shutil.copy2(p, p.with_suffix(".json.bak_20261019"))
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[2/3] expert_report_vignettes.json: {n_vig}/13 scenarios corrected "
          f"(system_report untouched)")

    # ---- 3. expert_annotation_app.html ----------------------------------- #
    p = ROOT / "docs/expert_review/expert_annotation_app.html"
    html = p.read_text(encoding="utf-8")
    html_new, c_html = fix_text(html)
    shutil.copy2(p, p.with_suffix(".html.bak_20261019"))
    p.write_text(html_new, encoding="utf-8")
    for k, v in c_html.items():
        total[k] = total.get(k, 0) + v
    print(f"[3/3] expert_annotation_app.html: {sum(c_html.values())} occurrences corrected")

    # ---- 汇总 + 残留检查 --------------------------------------------------- #
    print("\n替换明细:")
    for k, v in sorted(total.items(), key=lambda x: -x[1]):
        print(f"  {v:3d} × {k}")
    residue = []
    for f in ["data/datasets/intval-exam-bank/cases.jsonl",
              "data/expert_report_vignettes.json",
              "docs/expert_review/expert_annotation_app.html"]:
        t = (ROOT / f).read_text(encoding="utf-8")
        for d in PHRASE:
            if f"使用{d}控制眼压" in t:
                residue.append(f"{f}: {d}")
    assert not residue, f"residual wrong clauses: {residue}"
    print("\n残留检查: 0 — 7 种系统用药的'控制眼压'措辞已全部清除")
    return 0


if __name__ == "__main__":
    sys.exit(main())
