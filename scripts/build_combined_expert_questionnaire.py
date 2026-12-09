# -*- coding: utf-8 -*-
"""合成完整版临床医师意见问卷数据（两部分，2026-10-19 v3）。

背景：作者反馈 v2 问卷题目重复（乙酰唑胺×4、华法林×3，且 0068/0069 为同对组合），
并要求并入"病例分级"部分。本脚本重构选题：

  第一部分（临床建议 20 题）：
    - 16 条自 30 条池精选：15 种药物、12 条规则、无重复 (食物,药物) 对、gold 6/6/6
    - 2 条经典组合补跑系统输出（GOAT，arbiter 仅规则命中时触发）：
        intval_0044 甘草×乙酰唑胺（甘草低钾×CAI——经典 counseling 话题）
        intval_0119 圣约翰草×他克莫司（CYP3A4/P-gp 诱导——移植科最著名 FDI）
    - 2 条范围外安全拒识探针（必留）
  第二部分（病例分级 12 例，v3.1 眼科相关性重构——作者反馈"和眼科不太相关"）：
    - A组 文献病例 7 例：项目全部眼科相关 FDI 病例报告（咖啡×多佐胺、银杏×华法林、
      姜×利伐沙班、枸杞×华法林、西柚×他克莫司、姜×华法林、姜黄×他克莫司），
      带 PMID+摘要（GOAT 翻译，开卷）
    - B组 系统范围组合 5 例：检索过但无病例报告的组合（菠菜×华法林、大蒜×甘露醇、
      红茶×异山梨醇、芹菜×可乐定、西红花×阿司匹林）——明确标注凭经验判级
    说明：眼科食药交互文献本来就极度稀缺（论文核心论点），全部真实病例仅此 8 篇
    （枸杞×华法林 2 篇同组合取 1），不做无文献冒充
 gold 一律不写入产出 JSON 的 expert 侧字段（盲法）；判级比对在分析期回连机器 gold。

产出：data/expert_questionnaire_final.json（+ .bak 覆盖保护）
"""
from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))

SEED_NOTE = "curated 2026-10-19, no rng"
P1_IDS = ["intval_0003", "intval_0019", "intval_0022", "intval_0008", "intval_0030",
          "intval_0058", "intval_0068", "intval_0077", "intval_0078", "intval_0103",
          "intval_0109", "intval_0121", "intval_0127", "intval_0174", "intval_0184",
          "intval_0216"]
NEW_IDS = ["intval_0044", "intval_0119"]
OUT = ROOT / "data/expert_questionnaire_final.json"
ADVICE_TEXT = {
    "high": "建议规避该组合，并咨询眼科/临床药师",
    "medium": "可以，但建议限量、错时服用并加强监测",
    "low": "未见显著相互作用证据，无需特别限制",
    "unknown": "证据不足，建议进一步查证并随访",
}


def eval_new_items(cases_by_id: dict) -> dict:
    """对 2 条经典组合跑真实系统输出（与 run_phase5_eval full_system 同配置）。"""
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env", override=True)
    from mingmu_agent.llm_client import DualLLMClient
    from mingmu_agent.safety_agent import SafetyAgent, SafetyAgentConfig
    llm = DualLLMClient.from_env()
    agent = SafetyAgent(lightrag=None, llm_client=llm,
                        config=SafetyAgentConfig(use_lightrag=True, use_llm_arbiter=True, tiered_arbiter=True))
    out = {}
    for iid in NEW_IDS:
        it = cases_by_id[iid]
        t0 = time.time()
        rep = agent.evaluate(it["entity_a"], it["entity_b"], it.get("patient_factors") or [],
                             case_id=f"vignette_{iid}")
        ra = rep.risk_assessment
        evid = [{"ev_id": f"EV{j+1}", "evidence_id": d.get("evidence_id"), "title": d.get("title", ""),
                 "level": d.get("evidence_level"), "source": d.get("source", ""), "text": (d.get("text") or "")[:400]}
                for j, e in enumerate(rep.evidence or [])
                for d in [e.model_dump() if hasattr(e, "model_dump") else e]]
        out[iid] = {
            "vignette_id": iid, "kind": "intval",
            "gold_level_hidden": it["gold_risk_level"],
            "scenario": it["stem"].split("按本筛查系统的分级框架")[0].split("关于该组合")[0].strip(),
            "food": it["entity_a"], "drug": it["entity_b"],
            "patient_factors": it.get("patient_factors") or [],
            "system_report": {
                "risk_level": ra.risk_level.value if hasattr(ra.risk_level, "value") else str(ra.risk_level),
                "rationale": getattr(ra, "rationale", "") or "",
                "recommendation": getattr(ra, "recommendation", "") or "",
                "signals": [s.rule_id for s in (ra.signals or [])],
                "confidence": getattr(ra, "confidence_score", None),
                "evidence": evid,
                "report_text": rep.report_text or "",
            },
            "latency_sec": round(time.time() - t0, 1),
        }
        print(f"  eval {iid}: {it['entity_a']}×{it['entity_b']} -> {out[iid]['system_report']['risk_level']} "
              f"({out[iid]['latency_sec']}s)")
    return out


def reason_of(sr: dict) -> str:
    m = re.search(r"\*\*LLM 仲裁\*\*: (.+)", sr.get("report_text") or "")
    if not m:
        return ""
    r = re.sub(r"\[EV\d+\]", "", m.group(1)).strip()
    return re.sub(r"\s+", " ", r)[:150]


def main() -> int:
    pool30 = json.loads((ROOT / "data/expert_report_vignettes.json.bak_30_20261019").read_text(encoding="utf-8"))["vignettes"]
    by_id = {v["vignette_id"]: v for v in pool30}
    cases = [json.loads(l) for l in (ROOT / "data/datasets/intval-exam-bank/cases.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    cases_by_id = {c["item_id"]: c for c in cases}

    # ---- 第一部分 ---- #
    print("[P1] 精选 16 + 探针 2（复用既有系统输出，不重跑）")
    p1 = [by_id[i] for i in P1_IDS] + [by_id[i] for i in ("probe_kava_warfarin", "probe_echinacea_cyclosporine")]
    missing = [i for i in P1_IDS if i not in by_id]
    assert not missing, f"pool miss: {missing}"
    print("[P1] 补跑 2 条经典组合（GOAT）")
    new = eval_new_items(cases_by_id)
    p1_all = p1[:16] + [new["intval_0044"], new["intval_0119"]] + p1[16:]
    assert len(p1_all) == 20

    # ---- 第二部分（v3.1：眼科相关性重构，作者反馈"和眼科不太相关"） ---- #
    # A组 文献病例 7 例（项目全部眼科相关 FDI 病例报告，带 PMID+摘要，开卷）
    # B组 系统范围组合 5 例（检索过但无病例报告——明确标注凭经验判级，不冒充文献）
    print("[P2] A组 文献病例 7 + B组 系统范围组合 5（眼科相关性重构）")
    sample = json.loads((ROOT / "data/expert_annotation_tasks_sample.json").read_text(encoding="utf-8"))
    inscope = [json.loads(l) for l in (ROOT / "data/datasets/extval-literature-cases/cases_inscope.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    inscope_by_id = {c["case_id"]: c for c in inscope}

    CN_PAIR = {"grapefruit": "西柚", "tacrolimus": "他克莫司", "ginger": "姜", "warfarin": "华法林",
               "turmeric": "姜黄", "cranberry juice": "蔓越莓汁", "coffee": "咖啡", "dorzolamide": "多佐胺",
               "ginkgo": "银杏叶", "rivaroxaban": "利伐沙班", "gouqizi": "枸杞子"}

    def cn_pair(a: str, b: str) -> str:
        return f"{CN_PAIR.get(a, a)} × {CN_PAIR.get(b, b)}"

    LIT_IDS = ["inscope_27453705", "inscope_10994537", "inscope_30881279", "inscope_18281140",
               "extval_31231823", "extval_31281366", "extval_28104136"]
    RULE_IDS = ["inscope_ext_bocai_warfarin", "inscope_ext_dasuan_mannitol", "inscope_ext_hongcha_isosorbide",
                "inscope_ext_qincai_clonidine-eye", "inscope_ext_xihonghua_aspirin"]
    zh_by_cid = {t["case_id"]: t.get("abstract_zh") for t in sample["layer3"]}

    p2 = []
    for cid in LIT_IDS:
        c = inscope_by_id[cid]
        prov = c.get("provenance")
        pm = prov.get("pmid") if isinstance(prov, dict) else (prov[0].get("pmid") if isinstance(prov, list) and prov else None)
        title = prov.get("title") if isinstance(prov, dict) else (prov[0].get("title") if isinstance(prov, list) and prov else "")
        p2.append({"kind": "literature", "case_id": cid,
                   "title": title or cn_pair(c["entity_a"], c["entity_b"]),
                   "pair": cn_pair(c["entity_a"], c["entity_b"]),
                   "abstract_zh": (zh_by_cid.get(cid) or c.get("abstract") or "")[:800],
                   "pmid": pm, "year": (prov.get("year") if isinstance(prov, dict) else None)})
    for cid in RULE_IDS:
        c = inscope_by_id[cid]
        assert not c.get("abstract"), f"{cid} 意外带摘要——应归入 A 组"
        p2.append({"kind": "rule_derived", "case_id": cid,
                   "title": cn_pair(c["entity_a"], c["entity_b"]),
                   "pair": cn_pair(c["entity_a"], c["entity_b"]),
                   "abstract_zh": "", "pmid": None, "year": None})
    assert len(p2) == 12

    # ---- GOAT 翻译缺中文的文献摘要（sidecar 缓存，重跑不重复计费） ---- #
    cache_path = ROOT / "data/._l1_trans_cache.json"
    cache = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
    for t in p2:
        if not t["abstract_zh"] and t["case_id"] in cache:
            t["abstract_zh"] = cache[t["case_id"]]
    todo = [t for t in p2 if t["kind"] == "literature" and not t["abstract_zh"]]
    if todo:
        from dotenv import load_dotenv
        load_dotenv(ROOT / ".env", override=True)
        from mingmu_agent.llm_client import from_env_dual
        llm = from_env_dual()
        print(f"[P2] GOAT 翻译 {len(todo)} 条文献摘要...")
        for i, t in enumerate(todo, 1):
            src = inscope_by_id[t["case_id"]].get("abstract") or ""
            for attempt in range(3):
                try:
                    resp = llm.complete(
                        prompt=(t["title"] + "\n\n" + src)[:4000],
                        system="你是药学文献翻译。将英文病例摘要/文本翻译为简体中文，保留剂量、数值、专业术语准确；输出仅译文，不加评论。")
                    t["abstract_zh"] = resp.text.strip()
                    cache[t["case_id"]] = t["abstract_zh"]
                    cache_path.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
                    break
                except Exception as exc:  # noqa: BLE001
                    if attempt == 2:
                        print(f"  FAIL {t['case_id']}: {exc}")
                    time.sleep(2 ** attempt)
            if i % 5 == 0:
                print(f"  {i}/{len(todo)}")
        done = sum(1 for t in p2 if t["kind"] == "literature" and t["abstract_zh"])
        print(f"  翻译完成: {done}/7 条文献病例有中文摘要")

    # ---- 组装落盘 ---- #
    out = {
        "instrument": "mingmu_clinician_questionnaire_v3",
        "curated": SEED_NOTE,
        "p1": {
            "instruction": "每题一个青光眼患者咨询场景：先给出您的建议（4 选 1），再对照系统建议给认同度。",
            "items": [{
                "id": v["vignette_id"], "kind": v["kind"], "scenario": v["scenario"],
                "system_level": v["system_report"]["risk_level"],
                "system_advice": ADVICE_TEXT[v["system_report"]["risk_level"]],
                "reason": reason_of(v["system_report"]),
                "evidence_titles": [e.get("title", "") for e in (v["system_report"].get("evidence") or []) if e.get("title")][:2],
            } for v in p1_all],
        },
        "p2": {
            "instruction": "第二部分为病例分级。A 组为文献报道的真实病例（开卷，附摘要）；B 组为系统检索范围内暂无病例报告的组合，请按临床经验判断，不确定请选 D。",
            "items": p2,
        },
        "p2_gold_hidden": {  # 仅分析用，构建器断言其不进 HTML
            "literature": {c["case_id"]: (c.get("literature_claimed_level") or c.get("gold_risk_level"))
                           for c in inscope if c["case_id"] in LIT_IDS},
            "rule_derived": {c["case_id"]: c.get("gold_risk_level")
                             for c in inscope if c["case_id"] in RULE_IDS},
        },
    }
    if OUT.exists():
        bak = OUT.with_suffix(".json.bak")
        bak.write_text(OUT.read_text(encoding="utf-8"), encoding="utf-8")
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    # 自检
    drugs = [i["scenario"] for i in out["p1"]["items"]]
    pairs = [(v["food"], v["drug"]) for v in p1_all[:18]]
    assert len(set(pairs)) == 18, "P1 存在重复 (食物,药物) 对"
    from collections import Counter
    dc = Counter(v["drug"] for v in p1_all[:18])
    assert max(dc.values()) <= 2, f"药物重复超限: {dc}"
    lv = Counter(v["gold_level_hidden"] for v in p1_all[:18])
    print(f"\n落盘 {OUT.name}")
    print(f"P1: 18 intval + 2 探针 | 药物 {len(dc)} 种（最多×{max(dc.values())}）| gold 分布 {dict(lv)}")
    n_lit = sum(1 for t in p2 if t["kind"] == "literature" and t["abstract_zh"])
    print(f"P2: A组文献病例 7（中文摘要 {n_lit}/7）+ B组系统范围组合 5 = 12 例")
    return 0


if __name__ == "__main__":
    sys.exit(main())
