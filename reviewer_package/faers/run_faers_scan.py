# -*- coding: utf-8 -*-
"""Full FAERS disproportionality scan of the 473 rule-firing in-registry pairs.

For every food x drug pair on which the shipped rule file fires, query openFDA
drug/event counts for the food term, the drug term and both, then compute PRR,
ROR, chi-square and a BH q-value. The scan is a pharmacovigilance signal layer,
not an external cohort: FAERS has no food-exposure field and co-reporting is not
an interaction.

Outputs:
  docs/review_2026_12/data_collection/faers_scan_473_2026-12-11.csv
  docs/review_2026_12/data_collection/faers_scan_473_2026-12-11.json
"""
from __future__ import annotations

import csv
import io
import json
import math
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(".").resolve()
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.path.insert(0, str(ROOT / "src"))

from mingmu_agent.normalize import load_entity_a_registry, load_entity_b_registry
from mingmu_agent.risk_rules import load_rules, match_rules

BASE = "https://api.fda.gov/drug/event.json"
OUT_CSV = ROOT / "docs/review_2026_12/data_collection/faers_scan_473_2026-12-11.csv"
OUT_JSON = ROOT / "docs/review_2026_12/data_collection/faers_scan_473_2026-12-11.json"

FOOD_TERMS = {
    "bibo": "LONG PEPPER",
    "bocai": "SPINACH",
    "danggui": "DONG QUAI",
    "danshen": "DANSHEN",
    "dasuan": "GARLIC",
    "gancao": "LICORICE",
    "gaotangyinliao": None,
    "gouqizi": "GOJI",
    "heihujiao": "BLACK PEPPER",
    "hongcha": "BLACK TEA",
    "hongjiu": "RED WINE",
    "jiang": "GINGER",
    "jianghuang": "TURMERIC",
    "jiu": "ALCOHOL",
    "kafei": "CAFFEINE",
    "lvcha": "GREEN TEA",
    "nadou": "NATTO",
    "nongcha": "TEA",
    "qincai": "CELERY",
    "shanzha": "HAWTHORN",
    "shengyantcao": "ST JOHN'S WORT",
    "shuifuhuo": None,
    "tiancaigen": "BEETROOT",
    "xiancai": "AMARANTH",
    "xigrapefruit": "GRAPEFRUIT",
    "xihonghua": "SAFFRON",
    "xilanhua": "BROCCOLI",
    "yangcong": "ONION",
    "yinxingye": "GINKGO",
    "yuyigalan": "KALE",
}

DRUG_TERMS = {
    "acetazolamide": "ACETAZOLAMIDE",
    "acetylcholine-intraop": "ACETYLCHOLINE",
    "apraclonidine": "APRACLONIDINE",
    "aspirin": "ASPIRIN",
    "betaxolol": "BETAXOLOL",
    "bimatoprost": "BIMATOPROST",
    "bimatoprost-timolol": "GANFORT",
    "brimonidine": "BRIMONIDINE",
    "brimonidine-timolol": "COMBIGAN",
    "brinzolamide": "BRINZOLAMIDE",
    "brinzolamide-brimonidine": "SIMBRINZA",
    "brinzolamide-timolol": "AZARGA",
    "carbachol": "CARBACHOL",
    "carteolol": "CARTEOLOL",
    "clonidine-eye": "CLONIDINE",
    "clopidogrel": "CLOPIDOGREL",
    "cyclosporine": "CYCLOSPORINE",
    "dabigatran": "DABIGATRAN",
    "dichlorphenamide": "DICHLORPHENAMIDE",
    "dipivefrin": "DIPIVEFRIN",
    "dorzolamide": "DORZOLAMIDE",
    "dorzolamide-timolol": "COSOPT",
    "echothiophate": "ECHOTHIOPHATE",
    "epinephrine-topical": "EPINEPHRINE",
    "glycerin": "GLYCERIN",
    "isosorbide": "ISOSORBIDE",
    "latanoprost": "LATANOPROST",
    "latanoprost-timolol": "XALACOM",
    "latanoprostene-bunod": "LATANOPROSTENE BUNOD",
    "levobunolol": "LEVOBUNOLOL",
    "mannitol": "MANNITOL",
    "methazolamide": "METHAZOLAMIDE",
    "metipranolol": "METIPRANOLOL",
    "netarsudil": "NETARSUDIL",
    "netarsudil-latanoprost": "ROCKLATAN",
    "omidenepag": "OMIDENEPAG",
    "physostigmine": "PHYSOSTIGMINE",
    "pilocarpine": "PILOCARPINE",
    "rivaroxaban": "RIVAROXABAN",
    "tacrolimus": "TACROLIMUS",
    "tafluprost": "TAFLUPROST",
    "tafluprost-timolol": "TAFCOM",
    "timolol": "TIMOLOL",
    "travoprost": "TRAVOPROST",
    "travoprost-timolol": "DUOTRAV",
    "unoprostone": "UNOPROSTONE",
    "urea": "UREA",
    "warfarin": "WARFARIN",
}

_CACHE: dict[str, int] = {}
_CACHE_LOCK = threading.Lock()


def count(search: str) -> int:
    with _CACHE_LOCK:
        if search in _CACHE:
            return _CACHE[search]
    q = urllib.parse.urlencode({"search": search, "limit": 1})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(f"{BASE}?{q}", timeout=45) as r:
                n = int(json.load(r)["meta"]["results"]["total"])
            with _CACHE_LOCK:
                _CACHE[search] = n
            return n
        except urllib.error.HTTPError as e:
            if e.code == 404:
                with _CACHE_LOCK:
                    _CACHE[search] = 0
                return 0
            if e.code == 429:
                time.sleep(5 * (attempt + 1))
                continue
            if attempt == 4:
                raise
            time.sleep(2 * (attempt + 1))
        except Exception:
            if attempt == 4:
                raise
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(search)


def chi2_p(x: float) -> float:
    return math.erfc(math.sqrt(max(x, 0.0) / 2.0))


def bh(pvals: list[float]) -> list[float]:
    n = len(pvals)
    order = sorted(range(n), key=lambda i: pvals[i])
    q = [1.0] * n
    prev = 1.0
    for rank, i in enumerate(reversed(order), start=1):
        k = n - rank + 1
        val = min(prev, pvals[i] * n / k)
        q[i] = val
        prev = val
    return q


def fisher(a: int, b: int, c: int, d: int) -> float:
    """Two-sided Fisher exact p for a 2x2 table."""
    n = a + b + c + d
    row1, col1 = a + b, a + c
    def prob(x: int) -> float:
        return (math.comb(row1, x) * math.comb(n - row1, col1 - x)) / math.comb(n, col1)
    p0 = prob(a)
    lo, hi = max(0, col1 - (n - row1)), min(row1, col1)
    return min(1.0, sum(prob(x) for x in range(lo, hi + 1) if prob(x) <= p0 + 1e-12))


def main() -> int:
    A = load_entity_a_registry()
    B = load_entity_b_registry()
    rules = load_rules(ROOT / "configs/rules.yaml")
    pairs = []
    for aid, a in A.items():
        for bid, b in B.items():
            sig = match_rules(rules, a, b, [])
            if not sig:
                continue
            rank = {"low": 0, "medium": 1, "high": 2}
            top = max(sig, key=lambda s: rank.get(s.risk_level.value, 0))
            pairs.append({"food_id": aid, "drug_id": bid, "rule_id": top.rule_id,
                          "severity": top.risk_level.value})
    print(f"rule-firing pairs: {len(pairs)}")

    N = count("_exists_:receivedate")
    print(f"FAERS reports: {N}")

    # Prefetch every count concurrently; openFDA latency dominates the scan.
    searches: set[str] = set()
    for p in pairs:
        ft, dt = FOOD_TERMS.get(p["food_id"]), DRUG_TERMS.get(p["drug_id"])
        if ft and dt:
            searches.add(f'patient.drug.medicinalproduct:"{ft}"')
            searches.add(f'patient.drug.medicinalproduct:"{dt}"')
            searches.add(f'patient.drug.medicinalproduct:"{ft}" AND patient.drug.medicinalproduct:"{dt}"')
    print(f"queries to fetch: {len(searches)} (8 workers)")
    done = 0
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(count, s): s for s in searches}
        for _ in as_completed(futs):
            done += 1
            if done % 50 == 0:
                print(f"  fetched {done}/{len(searches)}", flush=True)

    rows = []
    for p in pairs:
        ft, dt = FOOD_TERMS.get(p["food_id"]), DRUG_TERMS.get(p["drug_id"])
        p["food_term"], p["drug_term"] = ft, dt
        if not ft or not dt:
            p.update({"status": "not_identifiable", "a": None})
            rows.append(p)
            continue
        ta = count(f'patient.drug.medicinalproduct:"{ft}"')
        tb = count(f'patient.drug.medicinalproduct:"{dt}"')
        a = count(f'patient.drug.medicinalproduct:"{ft}" AND patient.drug.medicinalproduct:"{dt}"')
        b, c = ta - a, tb - a
        d = N - a - b - c
        # Haldane-Anscombe correction for zero cells
        aa, bb, cc, dd = (a + 0.5, b + 0.5, c + 0.5, d + 0.5) if min(a, b, c, d) == 0 else (a, b, c, d)
        prr = (aa / (aa + bb)) / (cc / (cc + dd))
        ror = (aa * dd) / (bb * cc)
        chi = N * (aa * dd - bb * cc) ** 2 / ((aa + bb) * (cc + dd) * (aa + cc) * (bb + dd))
        pval = chi2_p(chi)
        p.update({"status": "evaluable" if a >= 3 else "sparse", "food_total": ta, "drug_total": tb,
                  "a": a, "b": b, "c": c, "d": d, "prr": prr, "ror": ror, "chi2": chi, "p": pval,
                  "oe": a / (ta * tb / N) if ta and tb else None})
        rows.append(p)
        print(f"{p['food_id']:16s} {p['drug_id']:24s} sev={p['severity']:6s} a={a:4d} PRR={prr:6.2f}")

    tested = [r for r in rows if r["status"] in ("evaluable", "sparse") and r.get("p") is not None]
    qs = bh([r["p"] for r in tested])
    for r, q in zip(tested, qs):
        r["q"] = q
        r["signal"] = bool(r["a"] >= 3 and r["prr"] >= 2 and r["chi2"] >= 4 and q < 0.05)
    for r in rows:
        if "q" not in r:
            r["q"] = None
            r["signal"] = False

    evaluable = [r for r in rows if r["status"] == "evaluable"]
    signals = [r for r in evaluable if r["signal"]]
    sev_hi = [r for r in evaluable if r["severity"] == "high"]
    sev_lo = [r for r in evaluable if r["severity"] != "high"]
    table = [[sum(1 for r in sev_hi if r["signal"]), sum(1 for r in sev_hi if not r["signal"])],
             [sum(1 for r in sev_lo if r["signal"]), sum(1 for r in sev_lo if not r["signal"])]]
    fp = fisher(table[0][0], table[0][1], table[1][0], table[1][1])

    summary = {
        "source": "openFDA drug/event, 2026-12-11",
        "reports_total": N,
        "pairs_total": len(rows),
        "not_identifiable": sum(1 for r in rows if r["status"] == "not_identifiable"),
        "sparse": sum(1 for r in rows if r["status"] == "sparse"),
        "evaluable": len(evaluable),
        "signals": len(signals),
        "signal_by_severity": {"high": table[0][0], "non_high": table[1][0]},
        "evaluable_by_severity": {"high": len(sev_hi), "non_high": len(sev_lo)},
        "fisher_high_vs_nonhigh": fp,
        "signal_definition": "a>=3, PRR>=2, chi2>=4, BH q<0.05",
    }
    OUT_JSON.write_text(json.dumps({"summary": summary, "pairs": rows}, ensure_ascii=False, indent=2),
                        encoding="utf-8")
    cols = ["food_id", "drug_id", "rule_id", "severity", "food_term", "drug_term", "status",
            "food_total", "drug_total", "a", "b", "c", "d", "prr", "ror", "chi2", "p", "q", "oe", "signal"]
    with OUT_CSV.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{r[k]:.6g}" if isinstance(r.get(k), float) else r.get(k, "")) for k in cols})
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"[write] {OUT_CSV}")
    print(f"[write] {OUT_JSON}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
