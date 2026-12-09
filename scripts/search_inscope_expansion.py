# -*- coding: utf-8 -*-
"""注册表内 food×drug 组合的 PubMed 系统检索（inscope 扩展候选发现）。"""
import io
import json
import os
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)

from dotenv import load_dotenv
load_dotenv(os.path.join(ROOT, ".env"), override=True)
API_KEY = os.environ.get("NCBI_API_KEY", "")


def esearch_count(term: str) -> tuple[int, list]:
    base = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
    url = (f"{base}?db=pubmed&term={urllib.parse.quote(term, safe='')}"
           f"&retmode=json&retmax=3"
           + (f"&api_key={API_KEY}" if API_KEY else ""))
    req = urllib.request.Request(url, headers={"User-Agent": "mingmu-inscope/1.0"})
    for attempt in range(2):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                d = json.loads(r.read().decode("utf-8"))
            return int(d["esearchresult"]["count"]), d["esearchresult"].get("idlist", [])
        except Exception as e:
            if attempt == 0:
                time.sleep(1)
                continue
            print(f"    [err] {type(e).__name__}: {e}")
            return 0, []
    return 0, []


def main() -> None:
    from mingmu_agent.normalize import load_entity_a_registry, load_entity_b_registry
    from mingmu_agent.risk_rules import load_rules, match_rules

    a_reg = load_entity_a_registry()
    b_reg = load_entity_b_registry()
    rules = load_rules()

    # 枚举所有规则触发的 food×drug 组合
    pairs = {}
    for a_id, a_rec in a_reg.items():
        for b_id, b_rec in b_reg.items():
            hits = match_rules(rules, a_rec, b_rec, [])
            for sig in hits:
                key = (a_id, b_id)
                if key not in pairs:
                    pairs[key] = {
                        "a_name": a_rec.primary_name,
                        "b_name": b_rec.generic_name,
                        "a_en": (a_rec.aliases[0] if a_rec.aliases else a_id),
                        "b_en": (b_rec.aliases[0] if b_rec.aliases else b_id),
                        "rules": [],
                        "severity": sig.risk_level.value,
                    }
                pairs[key]["rules"].append(sig.rule_id)

    print(f"规则可触发的 food×drug 组合: {len(pairs)} 对")

    # 逐对 PubMed 检索
    results = []
    for i, ((a_id, b_id), info) in enumerate(sorted(pairs.items())):
        a_q = info["a_en"] if len(info["a_en"]) > 1 else info["a_name"]
        b_q = info["b_en"] if len(info["b_en"]) > 1 else info["b_name"]
        term = f'("{a_q}"[tiab] AND "{b_q}"[tiab]) AND (interaction[tiab] OR "drug interactions"[MeSH])'
        count, pmids = esearch_count(term)
        if count > 0:
            results.append({
                "food_id": a_id, "food": info["a_name"], "drug_id": b_id, "drug": info["b_name"],
                "rules": info["rules"], "severity": info["severity"],
                "pubmed_hits": count, "pmids_sample": pmids[:3],
                "query": term,
            })
            print(f"  ★ {info['a_name']} × {info['b_name']} ({info['severity']}) rules={info['rules']} PubMed={count}")
        if (i + 1) % 50 == 0:
            print(f"  ... {i+1}/{len(pairs)}")

    out_path = os.path.join(ROOT, "outputs", "writer", "inscope_expansion_candidates.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump({
            "description": "Registry-internal food×drug pairs with PubMed interaction evidence — inscope expansion candidates",
            "total_combinations": len(pairs),
            "with_pubmed_evidence": len(results),
            "results": results,
        }, f, ensure_ascii=False, indent=1)
    print(f"\n[write] {out_path} ({len(results)} candidates with PubMed evidence)")


if __name__ == "__main__":
    main()
