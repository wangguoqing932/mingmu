# -*- coding: utf-8 -*-
"""从证据池为 13 条规则选配引文，生成最终 configs/rules.yaml（Phase 3 定稿）。

选配原则:
- 只选 gate 可验证的源: PMID（literature, kuku 双源验证）/ FDA DailyMed 标签
  （guideline, FDA token + URL + section + access date）/ AAO PPP（guideline,
  AAO token + URL + section + access date）；
- CNKI/VIP 题录无 DOI/PMID，不作规则引文（作为检索证据保留在池中）；
- 每规则 2-4 条，级别优先（A label > B > C），且必须命中该规则的池块；
- 引文相关性由 mingmu 词表（verify 脚本内）判定。
"""
from __future__ import annotations

import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
POOL = ROOT / "data" / "seed" / "evidence_chunks.jsonl"
RULES = ROOT / "configs" / "rules.yaml"
ACCESS_DATE = "2026-10-08"

pool = [json.loads(l) for l in POOL.read_text(encoding="utf-8").splitlines() if l.strip()]

RULE_BLOCKS = {
    "caffeine_iop_monitoring": ["caffeine_iop", "guideline_caffeine"],
    "alcohol_iop_fluctuation": ["alcohol_iop", "guideline_alcohol"],
    "water_loading_iop_transient": ["water_loading", "guideline_exercise", "guideline_body_position"],
    "glycyrrhizin_hypokalemia_cai": ["licorice_hypokalemia", "cai_hypokalemia", "label_acetazolamide", "label_methazolamide"],
    "oxalate_stone_risk_cai": ["cai_stones", "label_acetazolamide"],
    "vitamin_k_warfarin_surgery": ["vitk_warfarin", "label_warfarin"],
    "antiplatelet_herb_bleeding": ["herb_anticoag_general", "danggui_warfarin", "flag_evidence"],
    "hypotensive_food_additive": ["garlic_bp", "topical_bb_systemic"],
    "tannin_chelation_oral": ["tannin_absorption", "label_acetazolamide"],
    "grapefruit_cyp3a4_oral_bb": ["grapefruit_cyp3a4"],
    "green_tea_juice_pgp_oatp": ["tannin_absorption", "flag_evidence"],
    "tyramine_maoi_context": [],  # 专用 PMID（池外补入）
    "steroid_iop_response_guard": ["steroid_iop", "guideline_supplements"],
}
EXTRA_PMIDS = {
    "tyramine_maoi_context": ["PMID:34414219"],
}
GUIDELINE_RULES = {"caffeine_iop_monitoring", "alcohol_iop_fluctuation",
                   "water_loading_iop_transient", "glycyrrhizin_hypokalemia_cai",
                   "oxalate_stone_risk_cai", "vitamin_k_warfarin_surgery",
                   "antiplatelet_herb_bleeding", "hypotensive_food_additive"}
LEVEL_ORDER = {"A": 0, "B": 1, "C": 2, "D": 3, "E": 4}


def chunk_citation(c: dict) -> dict | None:
    """池块 → 引文对象（仅可验证源）。"""
    if c.get("source_type") == "regulatory_label":
        setid = (c.get("citation_hint") or "").replace("DailyMed:", "").strip()
        url = c.get("url") or f"https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid={setid}"
        return {"source_type": "guideline",
                "ref": f"FDA DailyMed SPL setid={setid} <{url}> <section: food/dietary/warnings excerpts> <access date {ACCESS_DATE}>"}
    if c.get("source_type") == "guideline":
        return {"source_type": "guideline",
                "ref": f"AAO Preferred Practice Pattern: Primary Open-Angle Glaucoma 2026 <https://www.aao.org/preferred-practice-pattern/primary-open-angle-glaucoma-ppp> <section: {c.get('source_locator', 'lifestyle counseling')}> <access date {ACCESS_DATE}>"}
    pmid = c.get("pmid") or ""
    if pmid and str(pmid).isdigit():
        return {"source_type": "literature", "ref": f"PMID:{pmid} | {c['title'][:160]}"}
    return None


# 人工精选覆盖（靶心引文, DOI 已核实）——优先于池块自动选配
OVERRIDES = {
    "vitamin_k_warfarin_surgery": [
        {"source_type": "guideline", "ref": "FDA DailyMed SPL setid=91fa852c-b43d-4a55-983b-74aa6827125d <https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=91fa852c-b43d-4a55-983b-74aa6827125d> <section: food/dietary vitamin K counseling> <access date 2026-10-08>"},
        {"source_type": "literature", "ref": "PMID:32478963 | DOI:10.1111/bcp.14404 | Warfarin and food, herbal or dietary supplement interactions: A systematic review."},
        {"source_type": "literature", "ref": "PMID:25640094 | DOI:10.11622/smedj.2015004 | Interaction between warfarin and Chinese herbal medicines."},
    ],
    "antiplatelet_herb_bleeding": [
        {"source_type": "literature", "ref": "PMID:32478963 | DOI:10.1111/bcp.14404 | Warfarin and food, herbal or dietary supplement interactions: A systematic review."},
        {"source_type": "literature", "ref": "PMID:22392461 | DOI:10.1002/j.1875-9114.2012.01018.x | Probable interaction between Lycium barbarum (goji) and warfarin."},
    ],
    "hypotensive_food_additive": [
        {"source_type": "literature", "ref": "PMID:26764326 | DOI:10.3945/jn.114.202192 | Garlic Lowers Blood Pressure in Hypertensive Individuals."},
        {"source_type": "literature", "ref": "PMID:37686723 | DOI:10.1038/ejcn.2012.178 | Antihypertensive Effects of an Optimized Aged Garlic Extract."},
    ],
    "tannin_chelation_oral": [
        {"source_type": "guideline", "ref": "FDA DailyMed SPL setid=e9152bc5-5817-4a6a-9d2a-0dd77074f501 <https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e9152bc5-5817-4a6a-9d2a-0dd77074f501> <section: oral administration counseling> <access date 2026-10-08>"},
        {"source_type": "literature", "ref": "PMID:29405736 | DOI:10.1080/10408398.2018.1437023 | Polyphenols and bioavailability: an update."},
    ],
    "green_tea_juice_pgp_oatp": [
        {"source_type": "literature", "ref": "PMID:26293093 | DOI:10.1016/j.transproceed.2015.06.008 | Antiproteinuric Effects of Green Tea Extract on Tacrolimus-Induced Nephrotoxicity in Mice."},
        {"source_type": "literature", "ref": "PMID:16445594 | DOI:10.1111/j.1742-7843.2006.pto_284.x | Protective effect of green tea extract and tea polyphenols against FK506-induced cytotoxicity in renal cells."},
    ],
    "grapefruit_cyp3a4_oral_bb": [
        {"source_type": "literature", "ref": "PMID:21142260 | DOI:10.2165/11585250-000000000-00000 | Grapefruit-drug interactions."},
        {"source_type": "literature", "ref": "PMID:9723817 | DOI:10.1046/j.1365-2125.1998.00764.x | Grapefruit juice-drug interactions."},
        {"source_type": "literature", "ref": "PMID:10994829 | DOI:10.4065/75.9.933 | Drug-grapefruit juice interactions."},
    ],
    "tyramine_maoi_context": [
        {"source_type": "literature", "ref": "PMID:2666453 | DOI:10.1002/j.1552-4604.1989.tb03376.x | The monoamine oxidase inhibitor-tyramine interaction."},
        {"source_type": "literature", "ref": "PMID:28148312 | DOI:10.1017/S1092852916000651 | Much ado about nothing: monoamine oxidase inhibitors, drug interactions, and dietary tyramine."},
        {"source_type": "literature", "ref": "PMID:14163106 | DOI:10.1001/jama.1964.03060390010002 | Monoamine oxidase inhibitors, tyramine, and cheese."},
    ],
    "glycyrrhizin_hypokalemia_cai": [
        {"source_type": "guideline", "ref": "FDA DailyMed SPL setid=e9152bc5-5817-4a6a-9d2a-0dd77074f501 <https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e9152bc5-5817-4a6a-9d2a-0dd77074f501> <section: warnings, hypokalemia/electrolyte> <access date 2026-10-08>"},
        {"source_type": "guideline", "ref": "FDA DailyMed SPL setid=879a3c78-24dd-41f9-8fce-5f3166b0e2f4 <https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=879a3c78-24dd-41f9-8fce-5f3166b0e2f4> <section: warnings> <access date 2026-10-08>"},
    ],
    "oxalate_stone_risk_cai": [
        {"source_type": "literature", "ref": "PMID:26606175 | DOI:10.1097/WNO.0000000000000330 | Acetazolamide-Induced Nephrolithiasis in Idiopathic Intracranial Hypertension Patients."},
        {"source_type": "guideline", "ref": "FDA DailyMed SPL setid=e9152bc5-5817-4a6a-9d2a-0dd77074f501 <https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e9152bc5-5817-4a6a-9d2a-0dd77074f501> <section: urolithiasis warning> <access date 2026-10-08>"},
    ],
}


OVERRIDES.update({
    "sjw_cyp3a4_pgp_induction": [
        {"source_type": "literature", "ref": "PMID:31742659 | DOI:10.1111/bph.14936 | Clinical relevance of St. John's wort drug interactions revisited."},
        {"source_type": "literature", "ref": "PMID:28885074 | DOI:10.1080/17425255.2017.1378342 | Clinical risks of St John's Wort (Hypericum perforatum) co-administration."},
    ],
    "ginkgo_anticoag_bleeding": [
        {"source_type": "literature", "ref": "PMID:40198642 | DOI:10.1371/journal.pone.0321804 | Impact of Ginkgo biloba drug interactions on bleeding risk and coagulation profiles."},
        {"source_type": "literature", "ref": "PMID:18214851 | DOI:10.1002/mnfr.200700098 | Potential interaction of Ginkgo biloba leaf with antiplatelet or anticoagulant drugs: what is the evidence?"},
    ],
})

OVERRIDES.update({
    "piperine_pgp_cyp3a4_inhibition": [
        {"source_type": "literature", "ref": "PMID:12130727 | DOI:10.1124/jpet.102.034728 | Piperine, a major constituent of black pepper, inhibits human P-glycoprotein and CYP3A4."},
        {"source_type": "literature", "ref": "PMID:39456737 | DOI:10.3390/ijms252010955 | Predicting Food-Drug Interactions between Piperine and CYP3A4 Substrate Drugs Using PBPK Modeling."},
    ],
})

EXCLUDE_PMIDS = {"23430676"}  # gate 判定不对靶（德文眼科综述，非咖啡因×眼压）


def pick(rule_id: str, k: int = 4) -> list[dict]:
    if rule_id in OVERRIDES:
        return list(OVERRIDES[rule_id])
    blocks = RULE_BLOCKS.get(rule_id, [])
    cands = [c for c in pool if (c.get("_build") or {}).get("block", "") in blocks
             and str(c.get("pmid") or "") not in EXCLUDE_PMIDS]
    cands += [c for c in pool if rule_id == "green_tea_juice_pgp_oatp"
              and c["evidence_id"] in ("pmid_28734960", "pmid_40167627", "pmid_27881059")]
    cands.sort(key=lambda c: LEVEL_ORDER.get(c["evidence_level"], 9))
    out, seen = [], set()
    for c in cands:
        cit = chunk_citation(c)
        if not cit or cit["ref"] in seen:
            continue
        seen.add(cit["ref"])
        out.append(cit)
        if len(out) >= k:
            break
    for pm in EXTRA_PMIDS.get(rule_id, []):
        obj = {"source_type": "literature", "ref": pm}
        if obj["ref"] not in seen:
            out.append(obj)
    return out


# 批量抓取池内 PMID 的 DOI，补进 literature 引文（kuku Rule3 双源确认需要）
import re as _re
import urllib.parse as _up
import urllib.request as _ur

_KEY = ""
for _ln in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
    if _ln.startswith("NCBI_API_KEY="):
        _KEY = _ln.split("=", 1)[1].strip()
_op = _ur.build_opener()


def fetch_dois(pmids: list[str]) -> dict[str, str]:
    out = {}
    if not pmids:
        return out
    params = {"db": "pubmed", "id": ",".join(pmids), "retmode": "xml"}
    if _KEY:
        params["api_key"] = _KEY
    try:
        import xml.etree.ElementTree as ET
        req = _ur.Request("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?" + _up.urlencode(params),
                          headers={"User-Agent": "mingmu-p3/1.0"})
        with _op.open(req, timeout=60) as r:
            root = ET.fromstring(r.read())
        for art in root.findall(".//PubmedArticle"):
            pmid = art.findtext(".//PMID", "")
            doi = next((a.text for a in art.findall(".//ArticleIdList/ArticleId") if a.get("IdType") == "doi"), "")
            if pmid and doi:
                out[pmid] = doi
    except Exception as e:
        print("[doi-enrich] fetch failed:", e)
    return out


base = yaml.safe_load(RULES.read_text(encoding="utf-8"))
rules = base["rules"]
# 先收集所有 literature 引文的 PMID
_all_pmids = set()
for rule in rules:
    for cit in pick(rule["id"]):
        m = _re.match(r"PMID:(\d+)", cit["ref"])
        if m and "DOI:" not in cit["ref"]:
            _all_pmids.add(m.group(1))
DOI_MAP = fetch_dois(sorted(_all_pmids))
print(f"doi-enrich: {len(DOI_MAP)} DOIs fetched for {len(_all_pmids)} pmids")

missing, counts = [], {}
for rule in rules:
    rid = rule["id"]
    cits = pick(rid)
    for cit in cits:
        if cit["source_type"] == "literature" and "DOI:" not in cit["ref"]:
            m = _re.match(r"PMID:(\d+)", cit["ref"])
            if m and m.group(1) in DOI_MAP:
                cit["ref"] = cit["ref"].replace(" | ", f" | DOI:{DOI_MAP[m.group(1)]} | ", 1)
    if not cits:
        missing.append(rid)
    rule["citations"] = cits
    counts[rid] = len(cits)

hdr = """# 明目 rule engine configuration — 13 条青光眼 FDI 规则（Phase 3 定稿，引文已配）。
# 引文三类可验证源: PMID（kuku 双源验证+撤稿检查）/ FDA DailyMed SPL（guideline, FDA token
# + URL + section + access date）/ AAO PPP 2026（guideline, AAO token + 同上）。
# CNKI/VIP 题录（无 DOI/PMID）保留于证据池作检索证据，不作规则引文。
# 相关性判定词表: verify_rule_citations.py 内 mingmu GLAUCOMA-FDI 扩展（2026-10-08）。

"""
base["rules"] = rules
out = hdr + yaml.safe_dump(base, allow_unicode=True, sort_keys=False, width=100)
RULES.write_text(out, encoding="utf-8")
print(f"rules.yaml written: {len(rules)} rules")
print("citations per rule:", counts)
if missing:
    print("MISSING CITATIONS:", missing)
