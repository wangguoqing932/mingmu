# -*- coding: utf-8 -*-
"""extval 临时实体抽取（审查修正 F1/F2 连锁：让数据集现在就存在 + 实测注册内比例）。

对 118 例阳性病例的 title+abstract 做 LLM 抽取（食物/药食同源暴露, 药物），
经注册表别名归一，产出临时 A×B 对（machine_extracted_pending_expert_verification）。
- 这不越盲：所有病例 provisional gold=high 已知，抽取的是实体身份不是判定；
- 专家后续工作从"从零创建对"降为"校验机器对"（更严谨也更快）；
- 输出注册内比例 → H1 可行性输入（OSF 冻结前必须已知）。
幂等：已抽取的 case 跳过。
"""
from __future__ import annotations

import json
import re
import sys
import io
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = Path(".")
CASES = ROOT / "data/datasets/extval-literature-cases/cases.jsonl"
OUT = ROOT / "data/datasets/extval-literature-cases/provisional_pairs.jsonl"

sys.path.insert(0, str(ROOT / "src"))
from mingmu_agent.llm_client import DualLLMClient  # noqa: E402
from mingmu_agent.normalize import resolve_entity_a, resolve_entity_b, load_entity_a_registry, load_entity_b_registry  # noqa: E402

JSON_RE = re.compile(r"\{.*\}", re.DOTALL)
SYSTEM = (
    "你是药物-食物相互作用病例的信息抽取器。从病例摘要中抽取："
    "①导致相互作用的食物/草药/膳食补充剂（通用名，中英文均可）；"
    "②涉及的关键药物（通用名）；③结局严重度提示（death/hospitalization/mild 等）。"
    "只输出一个 JSON：{\"food\":\"...\",\"drug\":\"...\",\"severity\":\"...\"}。"
    "无对应内容则留空字符串。不要输出任何其他文字。"
)


def judge(llm, text: str) -> dict:
    prompt = f"【病例摘要】\n{text[:2400]}\n\n请抽取并输出 JSON。"
    for attempt in range(2):
        resp = llm.complete(prompt, system=SYSTEM)
        m = JSON_RE.search(resp.text or "")
        if m:
            try:
                d = json.loads(m.group(0))
                return {k: str(d.get(k, ""))[:80] for k in ("food", "drug", "severity")}
            except Exception:
                pass
        prompt = prompt + "\n\n注意：只输出一个 JSON 对象。"
    return {"food": "", "drug": "", "severity": "", "error": "no_json"}


def main() -> None:
    llm = DualLLMClient.from_env()
    print(f"LLM: {llm.label} degraded={llm.degraded}")
    if llm.degraded:
        sys.exit(1)

    reg_a = load_entity_a_registry()
    reg_b = load_entity_b_registry()
    cases = [json.loads(l) for l in CASES.read_text(encoding="utf-8").splitlines() if l.strip()]

    done = {}
    if OUT.exists():
        for l in OUT.read_text(encoding="utf-8").splitlines():
            if l.strip():
                d = json.loads(l)
                if d.get("error") or not d.get("case_id"):
                    continue  # 残缺/错误行不缓存 → 本次重试
                done[d["case_id"]] = d

    out_rows = []
    n_both = n_in_reg = 0
    for i, c in enumerate(cases, 1):
        cid = c["case_id"]
        if cid in done:
            row = done[cid]
        else:
            text = (c.get("abstract") or c.get("provenance", [{}])[0].get("title", ""))
            ex = judge(llm, text)
            if ex.get("error"):
                ex2 = {"case_id": cid, **ex}
                done[cid] = ex2
                out_rows.append(ex2)
                continue
            done[cid] = ex
            row = dict(ex)
        # 归一
        fa = resolve_entity_a(row.get("food", ""))
        fb = resolve_entity_b(row.get("drug", ""))
        row["entity_a_raw"] = row.get("food", "")
        row["entity_b_raw"] = row.get("drug", "")
        row["entity_a_id"] = fa.entity_a_id if fa else ""
        row["entity_b_id"] = fb.entity_b_id if fb else ""
        row["in_registry"] = bool(fa and fb)
        row["status"] = "machine_extracted_pending_expert_verification"
        out_rows.append(row)
        if row.get("food") and row.get("drug"):
            n_both += 1
            if row["in_registry"]:
                n_in_reg += 1
        if i % 20 == 0:
            print(f"  ... {i}/{len(cases)}")

    OUT.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in out_rows), encoding="utf-8")
    n = len(cases)
    print(f"\n[done] cases={n} extracted_with_both={n_both} in_registry_both={n_in_reg} "
          f"ratio={n_in_reg / max(1, n_both):.0%} (of both-extracted), "
          f"{n_in_reg / max(1, n):.0%} (of all cases)")


if __name__ == "__main__":
    main()
