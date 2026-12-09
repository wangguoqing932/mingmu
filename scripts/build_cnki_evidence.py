# -*- coding: utf-8 -*-
"""CNKI 题录 → 明目证据池（step 2/2：LLM 相关性复核 + 分级入 staging）。

输入: data/processed/cnki_records.jsonl（parse_cnki_exports.py 输出）
输出: data/processed/cnki_evidence_staging.jsonl（相关条目，含 verdict 留痕）
      data/processed/cnki_llm_verdicts.jsonl（全量判定，含不相关）

分级: 标题含 指南/共识 → B（国产共识面，source 注明）
      期刊 → C；学位论文/会议 → E；其余 → E
相关性判定: DeepSeek（主通道），prompt 只给题录信息，要求 JSON verdict；
      LLM 失败/降级 → 记 verdict_error 待重跑，不阻塞。
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REC = ROOT / "data" / "processed" / "cnki_records.jsonl"
OUT = ROOT / "data" / "processed" / "cnki_evidence_staging.jsonl"
VERDICTS = ROOT / "data" / "processed" / "cnki_llm_verdicts.jsonl"

SCOPE = (
    "明目项目：青光眼及眼科药物治疗背景下，食物/药食同源物质×药物相互作用（FDI）的可解释筛查。"
    "相关：具体食物/中药与具体药物的相互作用、不良反应机制、临床病例；青光眼药物治疗、"
    "饮食/生活方式与眼压；抗凝抗栓与眼科手术；中西药相互作用；相关指南/专家共识。"
    "不相关：单纯手术技巧、护理、动物实验药理（无临床指向）、与眼科及FDI均无关的文献。"
)

_JSON_RE = re.compile(r"\{.*\}", re.DOTALL)


def judge_one(llm, rec: dict) -> dict:
    title = rec.get("title", "")
    abstract = (rec.get("abstract") or "")[:800]
    prompt = (
        f"【项目范围】{SCOPE}\n\n"
        f"【文献题录】\n标题: {title}\n"
        f"作者: {', '.join(rec.get('authors', [])[:4])}\n"
        f"期刊: {rec.get('venue', '')} {rec.get('year', '')}\n"
        f"摘要: {abstract or '（无）'}\n\n"
        '请判定该文献是否与项目范围相关。输出单个 JSON：'
        '{"relevant": true/false, "reason": "一句话理由", '
        '"food_hint": "相关食物/中药中文名或空串", '
        '"drug_hint": "相关药物中文名或空串"}'
    )
    resp = llm.complete(prompt, system="你是医学文献相关性判定器，只输出 JSON。")
    if resp.degraded:
        return {"verdict": "error", "reason": resp.text[:100]}
    if not _JSON_RE.search(resp.text or ""):
        # 无花括号：二次追问，强制纯 JSON
        resp = llm.complete(
            prompt + "\n\n注意：只输出一个 JSON 对象，不要任何其他文字。",
            system="你是医学文献相关性判定器，只输出 JSON。",
        )
        if resp.degraded:
            return {"verdict": "error", "reason": "degraded_on_retry"}
    try:
        m = _JSON_RE.search(resp.text or "")
        if m is None:
            return {"verdict": "error", "reason": "no_json_after_retry"}
        d = json.loads(m.group(0))
        return {
            "verdict": "relevant" if d.get("relevant") else "irrelevant",
            "reason": str(d.get("reason", ""))[:150],
            "food_hint": str(d.get("food_hint", ""))[:40],
            "drug_hint": str(d.get("drug_hint", ""))[:40],
        }
    except Exception as e:
        return {"verdict": "error", "reason": f"parse:{type(e).__name__}"}


POPULAR_VENUES = ["大众健康", "家庭医药", "江苏卫生保健", "当代护士", "医药养生保健报",
                  "健康必读", "家庭医学", "家庭科技", "祝您健康", "食品与健康", "赤脚医生杂志"]


def level_of(rec: dict, verdict: dict) -> str:
    title = rec.get("title", "")
    venue = rec.get("venue", "")
    if re.search(r"指南|共识|规范", title):
        return "B"
    if any(v in venue for v in POPULAR_VENUES):
        return "E"  # 消费型科普/护理刊非同行评接
    if rec.get("doc_type") in ("thesis", "conference"):
        return "E"
    return "C"


def main(rec_path: Path | None = None, out_prefix: str = "cnki") -> None:
    _rec = rec_path or REC
    _staging = OUT.parent / f"{out_prefix}_evidence_staging.jsonl"
    _verdicts = VERDICTS.parent / f"{out_prefix}_llm_verdicts.jsonl"
    if not _rec.exists():
        print("[build] no records — 先跑 parse_cnki_exports.py 并放入导出文件")
        return
    from mingmu_agent.llm_client import DualLLMClient

    llm = DualLLMClient.from_env()
    print(f"LLM: {llm.label} degraded={llm.degraded}")
    if llm.degraded:
        print("[build] LLM 不可用，无法做相关性判定（ refuses to guess）。退出。")
        sys.exit(1)

    records = [json.loads(l) for l in _rec.read_text(encoding="utf-8").splitlines() if l.strip()]
    # 已判定的跳过（幂等续跑）
    done = {}
    if _verdicts.exists():
        for l in _verdicts.read_text(encoding="utf-8").splitlines():
            if l.strip():
                d = json.loads(l)
                done[d["rec_id"]] = d

    stagings, out_v = [], []
    for i, rec in enumerate(records, 1):
        rid = rec["rec_id"]
        if rid in done:
            v = done[rid]
        else:
            v = judge_one(llm, rec)
            if v["verdict"] != "error":
                done[rid] = v
        out_v.append({"rec_id": rid, **v})
        if v["verdict"] == "relevant":
            level = level_of(rec, v)
            stagings.append({
                "evidence_id": f"{out_prefix}_{rid.replace('::', '_').replace('.', '_')}",
                "title": rec["title"],
                "source": f"{rec.get('venue', '')} ({out_prefix.upper()} 中文文献)",
                "source_type": "literature_zh",
                "evidence_level": level,
                "evidence_relation": "primary" if level in ("B", "C") else "supporting",
                "source_locator": f"{rec.get('year', '')}; {rec.get('file', '')}",
                "citation_hint": f"{out_prefix.upper()}:{rec.get('doi') or rid}",
                "pmid": "", "doi": rec.get("doi", ""),
                "verification_status": "llm_relevance_checked",
                "source_quality_rank": "",
                "entities_a": [v["food_hint"]] if v.get("food_hint") else [],
                "entities_b": [v["drug_hint"]] if v.get("drug_hint") else [],
                "risk_types": [],
                "text": (rec.get("abstract") or rec["title"])[:1500],
                "url": "",
                "weight": 1,
                "_build": {"batch": out_prefix, "block": f"{out_prefix}_{rec.get('file', '')}"},
            })
        if i % 20 == 0:
            print(f"  ... {i}/{len(records)}")

    OUT.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in stagings), encoding="utf-8")
    _staging.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in stagings), encoding="utf-8")
    _verdicts.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in out_v), encoding="utf-8")
    from collections import Counter
    print(f"\n[done] records={len(records)} relevant={len(stagings)} "
          f"levels={dict(Counter(s['evidence_level'] for s in stagings))} errors={sum(1 for v in out_v if v['verdict'] == 'error')}")
    print(f"       -> {_staging}")


if __name__ == "__main__":
    import argparse

    _ap = argparse.ArgumentParser()
    _ap.add_argument("--records", default=None, help="题录 JSONL（缺省 cnki_records.jsonl）")
    _ap.add_argument("--prefix", default="cnki", help="输出前缀（vip/cnki/...）")
    _a = _ap.parse_args()
    main(Path(_a.records) if _a.records else None, _a.prefix)
    print(f"       -> {OUT}")

