# -*- coding: utf-8 -*-
"""Phase 2 batch2：FDA DailyMed 说明书 → Level A 证据块（v2 修复版）。

改进（相对 v1）：
- 每药多候选 setid（备选搜索名 × 前若干条结果），抓取后按 (段落数, food命中数) 择优；
- 幂等：旧行解析为 dict 再过滤；
- extra_kws 为排序加分项而非硬过滤（眼科滴眼液说明书 food 文本天然稀少）。
"""
from __future__ import annotations

import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "seed" / "evidence_chunks.jsonl"

opener = urllib.request.build_opener()
HDRS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) mingmu-phase2/1.0"}
SVC = "https://dailymed.nlm.nih.gov/dailymed/services/v2"

# 药物: (entity_b_id, [备选搜索名], 风险类型)
TARGETS = [
    ("acetazolamide", ["diamox sequels", "acetazolamide tablet", "acetazolamide"], "pharmacodynamic_electrolyte;physiological_nephrolithiasis"),
    ("methazolamide", ["methazolamide"], "pharmacodynamic_electrolyte"),
    ("timolol", ["timolol maleate ophthalmic solution", "timolol ophthalmic"], "pharmacodynamic_hypotension"),
    ("dorzolamide", ["dorzolamide ophthalmic solution", "dorzolamide timolol"], "pharmacodynamic_electrolyte"),
    ("brinzolamide", ["brinzolamide", "azopt", "brinzolamide brimonidine"], "pharmacodynamic_electrolyte"),
    ("warfarin", ["coumadin", "warfarin sodium tablet"], "pharmacodynamic_anticoagulant"),
    ("latanoprost", ["latanoprost ophthalmic solution", "xalatan"], "pharmacodynamic_iop"),
    ("mannitol", ["osmitrol", "mannitol injection"], "pharmacodynamic_hypotension"),
]

FOOD_KWS = re.compile(
    r"(food|diet|alcohol|ethanol|caffeine|coffee|tea|grapefruit|tyramine|vitamin k|"
    r"green leaf|potassium|licorice|ginger|garlic|herbal|supplement|cranberry|mango|turmeric|soybean)",
    re.IGNORECASE,
)


def _get(url: str) -> bytes | None:
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=HDRS)
            with opener.open(req, timeout=40) as r:
                return r.read()
        except Exception as e:
            if attempt == 2:
                print(f"  [WARN] {url[:110]} :: {e}")
                return None
            time.sleep(2 * (attempt + 1))
    return None


def search_setids(name: str, limit: int = 6) -> list[tuple[str, str]]:
    raw = _get(f"{SVC}/spls.json?" + urllib.parse.urlencode({"drug_name": name}))
    if not raw:
        return []
    try:
        data = json.loads(raw.decode("utf-8")).get("data", [])
    except Exception:
        return []
    return [(d.get("setid", ""), (d.get("title") or "")[:90]) for d in data[:limit]]


def strip_xml(xml: bytes) -> list[str]:
    text = xml.decode("utf-8", errors="ignore")
    text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", text, flags=re.DOTALL | re.IGNORECASE)
    paras = re.split(r"</[a-zA-Z][^>]*>", text, flags=re.IGNORECASE)
    out = []
    for p in paras:
        t = re.sub(r"<[^>]+>", " ", p)
        t = re.sub(r"\s+", " ", t).strip()
        if 60 <= len(t) <= 3000:
            out.append(t)
    return out


def best_label(names: list[str]) -> tuple[str, str, list[str]] | None:
    """跨备选名 × 候选 setid 择优：food 命中段最多者。"""
    best = None  # (hits, setid, title, paras)
    for name in names:
        for setid, title in search_setids(name):
            raw = _get(f"{SVC}/spls/{setid}.xml")
            time.sleep(0.3)
            if not raw:
                continue
            paras = strip_xml(raw)
            hits = [p for p in paras if FOOD_KWS.search(p)]
            if best is None or len(hits) > len(best[0]):
                best = (hits, setid, title, paras)
            if best and len(best[0]) >= 8:  # 足够好，提前停
                break
        if best and len(best[0]) >= 8:
            break
    if not best:
        return None
    return best[1], best[2], best[3]  # setid, title, paras


def main() -> None:
    # 幂等：旧行 dict 化，剔除旧 DailyMed 行；并对 (setid, 文本) 跨目标去重
    rows: list[dict] = []
    if OUT.exists():
        for ln in OUT.read_text(encoding="utf-8").splitlines():
            if not ln.strip():
                continue
            r = json.loads(ln)
            if isinstance(r, str):  # 首版崩溃遗留的字符串行，直接修复为 dict
                try:
                    r = json.loads(r)
                except Exception:
                    continue
            if not isinstance(r, dict):
                continue
            if not r.get("evidence_id", "").startswith("dailymed_"):
                rows.append(r)

    total = 0
    for ent_id, names, risk_types in TARGETS:
        picked = best_label(names)
        if not picked:
            print(f"[{ent_id}] no usable label")
            continue
        setid, title, paras = picked
        hits, seen = [], set()
        for p in paras:
            if FOOD_KWS.search(p) and p not in seen:
                seen.add(p)
                hits.append(p)
        print(f"[{ent_id}] setid={setid[:10]}.. paras={len(paras)} food-hits={len(hits)} | {title}")
        time.sleep(0.3)
        taken_texts = set()
        for i, p in enumerate(hits[:15], 1):
            if p in taken_texts:
                continue
            taken_texts.add(p)
            rows.append({
                "evidence_id": f"dailymed_{setid[:12]}_{i}",
                "title": f"{ent_id} FDA 说明书节选 (food/dietary 相关段落 {i})",
                "source": "DailyMed (FDA SPL)",
                "source_type": "regulatory_label",
                "evidence_level": "A",
                "evidence_relation": "primary",
                "source_locator": f"setid={setid}; excerpt {i}",
                "citation_hint": f"DailyMed:{setid}",
                "pmid": "", "doi": "",
                "verification_status": "pending_gate",
                "source_quality_rank": "",
                "entities_a": [],
                "entities_b": [ent_id],
                "risk_types": risk_types.split(";"),
                "text": p,
                "url": f"https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid={setid}",
                "weight": 1,
                "_build": {"batch": "dailymed_2", "block": f"label_{ent_id}"},
            })
            total += 1
        time.sleep(0.3)

    OUT.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    levels = {}
    for r in rows:
        levels[r["evidence_level"]] = levels.get(r["evidence_level"], 0) + 1
    print(f"\n[done] dailymed new={total} pool_total={len(rows)} levels={levels}")


if __name__ == "__main__":
    main()
