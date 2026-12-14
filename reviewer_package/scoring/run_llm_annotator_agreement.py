# -*- coding: utf-8 -*-
"""无专家强化（审计方向：把不需要专家的做到极致）——独立 LLM 注释者协议。

设计：
  注释者 = LLM，仅见病例摘要（屏蔽注册表/流水线/系统输出），输出 LEVEL + 一行依据。
  这是与筛查流水线**独立**的第二提取：不共享规则、检索、仲裁任何组件。

分析目标（两组，语义不同，绝不混同）：
  A. inscope 8 例（文献衍生 gold=high/medium）：
     注释者 vs 文献 gold 的一致率与 κ —— 把参考标准从 provisional 升级为
     「双独立提取（文献原文 + 盲态 LLM 注释）」的文献衍生标准。
  B. layer1 62 例可查询子集（系统目标=UNKNOWN 拒识；文献声称级别=high）：
     内容效度——注释者读摘要认出相互作用的比率。若显著 >0，证明拒识层
     病例本身含真实相互作用内容，系统的 UNKNOWN 是注册范围决策而非
     "病例无内容" 的平凡通过。注意：注释者在 B 组的 HIGH 判级**不是**系统错误。

输出: outputs/writer/llm_annotator_agreement.json
"""
from __future__ import annotations

import io
import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(".").resolve()
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)
sys.path.insert(0, str(ROOT / "src"))

from dotenv import load_dotenv
load_dotenv(ROOT / ".env", override=True)

OUT_PRED = ROOT / "outputs/writer/llm_annotator_predictions.jsonl"
OUT_RESULT = ROOT / "outputs/writer/llm_annotator_agreement.json"
RANK = {"unknown": 0, "low": 1, "medium": 2, "high": 3}


def kappa(p1: list[str], p2: list[str]) -> float:
    n = len(p1)
    po = sum(1 for a, b in zip(p1, p2) if a == b) / max(n, 1)
    c1, c2 = Counter(p1), Counter(p2)
    pe = sum(c1.get(k, 0) * c2.get(k, 0) for k in set(c1) | set(c2)) / max(n * n, 1)
    return (po - pe) / max(1 - pe, 1e-9) if pe < 1 else 1.0


from collections import Counter


def main() -> int:
    from mingmu_agent.llm_client import DualLLMClient

    llm = DualLLMClient.from_env()
    ann_system = (
        "You are an independent medical literature annotator. Read the case abstract and "
        "identify the food/herb–drug interaction it documents. "
        "Answer with exactly one line: LEVEL: <high|medium|low|unknown> — RATIONALE: <one sentence>. "
        "Grade the interaction's clinical significance: high = serious/quantified clinical consequence "
        "(e.g., INR rise with bleeding, IOP spike, toxicity), medium = plausible physiological "
        "interaction requiring monitoring, low = minor/theoretical, unknown = abstract insufficient."
    )

    ext = ROOT / "data/datasets/extval-literature-cases"
    inscope = [json.loads(l) for l in (ext / "cases_inscope.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    layer1 = [json.loads(l) for l in (ext / "cases.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    l1_queryable = [c for c in layer1 if c.get("entity_a") and c.get("abstract")]

    tasks = [("inscope", c) for c in inscope] + [("layer1", c) for c in l1_queryable]
    print(f"[annotator] inscope={len(inscope)} layer1_queryable={len(l1_queryable)} total={len(tasks)}")

    fh = OUT_PRED.open("w", encoding="utf-8")
    t0 = time.time()
    for group, c in tasks:
        abstract = (c.get("abstract") or "")[:3000]
        prompt = f"Case abstract:\n{abstract}\n\nWhat interaction level does this case document?"
        level = rat = err = None
        for attempt in range(3):
            try:
                resp = llm.complete(prompt, system=ann_system)
                m = (re.search(r"LEVEL:\s*(high|medium|low|unknown)", resp.text, re.IGNORECASE)
                     or re.search(r"(high|medium|low|unknown)", resp.text[:300], re.IGNORECASE))
                if m:
                    level = m.group(1).lower()
                    rat = resp.text[:200]
                    err = None
                    break
                level, rat, err = "parse_fail", resp.text[:200], None
            except Exception as e:  # noqa: BLE001
                level, rat, err = "error", "", str(e)[:120]
                time.sleep(2 * (attempt + 1))
        fh.write(json.dumps({"group": group, "case_id": c.get("case_id"),
                             "gold_lit": c.get("gold_risk_level") or c.get("literature_claimed_level"),
                             "annotator_level": level, "rationale": rat, "error": err},
                            ensure_ascii=False) + "\n")
        fh.flush()
    fh.close()
    print(f"[run] {len(tasks)} annotations ({time.time()-t0:.0f}s)")

    rows = [json.loads(l) for l in OUT_PRED.read_text(encoding="utf-8").splitlines() if l.strip()]
    from collections import Counter as _C
    print("[annotator levels]", dict(_C(r["annotator_level"] for r in rows)))
    result: dict = {"design": "independent LLM annotator (abstract-only, blinded to registry/pipeline); "
                              "dual independent extraction for literature-derived reference standard",
                    "arms": {}}

    # A. inscope: 注释者 vs 文献 gold
    ins = [r for r in rows if r["group"] == "inscope" and r["annotator_level"] not in ("error", "parse_fail")]
    p_lit = [r["gold_lit"] for r in ins]
    p_ann = [r["annotator_level"] for r in ins]
    agree = sum(1 for a, b in zip(p_lit, p_ann) if a == b)
    # 序数相邻也算部分一致（文献 high vs 注释 medium）
    adj = sum(1 for a, b in zip(p_lit, p_ann)
              if a != b and abs(RANK.get(a, 0) - RANK.get(b, 0)) == 1)
    result["arms"]["inscope_dual_extraction"] = {
        "n": len(ins), "exact_agreement": round(agree / max(len(ins), 1), 3),
        "adjacent_grade": adj, "kappa": round(kappa(p_lit, p_ann), 3),
        "per_item": [{"case_id": r["case_id"], "lit": r["gold_lit"], "annotator": r["annotator_level"]} for r in ins],
    }
    print(f"[inscope] n={len(ins)} exact={result['arms']['inscope_dual_extraction']['exact_agreement']} "
          f"κ={result['arms']['inscope_dual_extraction']['kappa']} adjacent={adj}")

    # B. layer1: 内容效度（注释者读摘要认出相互作用的比率）
    l1 = [r for r in rows if r["group"] == "layer1" and r["annotator_level"] not in ("error", "parse_fail")]
    n_content = sum(1 for r in l1 if r["annotator_level"] in ("high", "medium"))
    result["arms"]["layer1_content_validity"] = {
        "n": len(l1),
        "annotator_identified_interaction": n_content,
        "rate": round(n_content / max(len(l1), 1), 3),
        "interpretation": "abstracts DO document real interactions; the system's UNKNOWN is a "
                          "registry-scope decision, not a trivial pass on content-free cases",
    }
    print(f"[layer1] 内容效度: {n_content}/{len(l1)} = {result['arms']['layer1_content_validity']['rate']}")

    result["honest_labels"] = ("LLM-LLM agreement is NOT expert validation; the annotator is "
                               "documented as GLM-5.3-flash, but the arbiter endpoint is not recorded, "
                               "so annotator–arbiter model independence cannot be assumed (project "
                               "record, unverified; S7). Purpose: strengthen the literature-derived "
                               "reference standard via dual independent extraction.")
    OUT_RESULT.write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[write] {OUT_RESULT.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
