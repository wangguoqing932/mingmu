"""Machine verification of the expert-vignette reports (OSF A5, metric D; 20 since 2026-10-19 reduction).

Three checks:
  1. citation_integrity (deterministic): every [EVn] marker in the report maps
     to an existing evidence entry; no dangling references.
  2. entailment_grounding (LLM-as-judge, 1 call/report): per-claim verdicts
     (entail / contradict / unverifiable) of report statements vs cited evidence.
  3. self_consistency (test-retest): 10-case subsample re-run x2 -> level flip rate.

Output: outputs/phase5_machine_verification.json
GOAT cost: ~30 judge + ~20 retest calls.
"""
from __future__ import annotations

import json
import random
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
VIN = ROOT / "data/expert_report_vignettes.json"
OUT = ROOT / "outputs/phase5_machine_verification.json"
SEED = 20261012

JUDGE_SYSTEM = ("你是严格的证据核验员。给定一份筛查系统报告与其引用的证据条目全文，"
                "只抽取报告中【带 [EVn] 引用标记的事实性论断】（建议/程序性语句不在核验范围），逐条判定："
                "entail=所引证据明确支撑；contradict=所引证据与论断矛盾；unverifiable=所引证据不含该信息。"
                "只输出 JSON：{\"claims\": [{\"claim\": \"...\", \"evidence\": \"EVn\", \"verdict\": \"entail|contradict|unverifiable\"}]}，不要输出其他文字。")

FULL_TEXT: dict[str, str] = {}


def _full_text(evidence_id: str | None, fallback: str) -> str:
    if not FULL_TEXT:
        pool = ROOT / "data/seed/evidence_chunks.jsonl"
        for line in pool.read_text(encoding="utf-8").splitlines():
            if line.strip():
                c = json.loads(line)
                FULL_TEXT[c["evidence_id"]] = c.get("text") or ""
    return FULL_TEXT.get(evidence_id or "", fallback)


def citation_integrity(v: dict) -> dict:
    text = (v["system_report"].get("rationale") or "") + " " + (v["system_report"].get("report_text") or "")
    refs = set(re.findall(r"\[(EV\d+)\]", text)) | set(re.findall(r"EV(\d+)\b", text) and {f"EV{n}" for n in re.findall(r"\bEV(\d+)\b", text)})
    available = {e["ev_id"] for e in v["system_report"]["evidence"]}
    dangling = sorted(r for r in refs if r not in available)
    return {"refs_made": sorted(refs), "dangling": dangling, "pass": not dangling}


def llm_judge(llm, v: dict) -> dict:
    ev_text = "\n\n".join(f"[{e['ev_id']}] ({e['level']}, {e['source']}) {e['title']}: "
                          f"{_full_text(e.get('evidence_id'), e['text'])[:1200]}"
                          for e in v["system_report"]["evidence"]) or "（无引用证据）"
    report_body = (v["system_report"].get("report_text") or "").strip()
    if not report_body:
        report_body = (f"风险等级：{v['system_report']['risk_level']}\n"
                       f"机制解释：{v['system_report'].get('rationale','')}\n"
                       f"建议：{v['system_report'].get('recommendation','')}")
    prompt = f"【系统报告】\n{report_body[:5000]}\n\n【引用证据】\n{ev_text[:6000]}"
    for attempt in range(3):
        try:
            resp = llm.complete(prompt=prompt, system=JUDGE_SYSTEM)
            raw = resp.text.strip()
            m = re.search(r"\{.*\}", raw, re.S)
            return json.loads(m.group(0)) if m else {"claims": []}
        except Exception as exc:  # noqa: BLE001
            if attempt == 2:
                return {"claims": [], "error": str(exc)[:120]}
            time.sleep(2 ** attempt)
    return {"claims": []}


def main() -> int:
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env", override=True)
    from run_phase5_eval import get_safety_agent

    data = json.loads(VIN.read_text(encoding="utf-8"))
    vignettes = data["vignettes"]
    rng = random.Random(SEED)
    retest_pool = rng.sample([v for v in vignettes if v["kind"] == "intval"], 10)
    agent = get_safety_agent()
    from mingmu_agent.llm_client import from_env_dual
    llm = from_env_dual()

    results = []
    for i, v in enumerate(vignettes, 1):
        ci = citation_integrity(v)
        judge = llm_judge(llm, v)
        claims = judge.get("claims", [])
        verdicts = [c.get("verdict") for c in claims]
        entail = verdicts.count("entail")
        contradict = verdicts.count("contradict")
        unver = verdicts.count("unverifiable")
        results.append({
            "vignette_id": v["vignette_id"], "risk_level": v["system_report"]["risk_level"],
            "citation_integrity": ci, "n_claims": len(claims),
            "entail": entail, "contradict": contradict, "unverifiable": unver,
            "grounding_rate": round(entail / len(claims), 3) if claims else None,
            "has_contradiction": contradict > 0,
            "claims": claims,
        })
        print(f"  [{i}/{len(vignettes)}] {v['vignette_id']}: claims={len(claims)} entail={entail} contra={contradict} dangling={len(ci['dangling'])}")

    # self-consistency (test-retest)
    judge_only = "--judge-only" in sys.argv
    if judge_only and OUT.exists():
        prev = json.loads(OUT.read_text(encoding="utf-8"))
        retest_rows = prev.get("retest", [])
        flip = sum(1 for r in retest_rows if not r.get("stable"))
    else:
        flip = 0
        retest_rows = []
        for v in retest_pool:
            levels = [v["system_report"]["risk_level"]]
            for k in range(2):
                rep = agent.evaluate(v["food"], v["drug"], v["patient_factors"], case_id=f"retest_{v['vignette_id']}_{k}")
                levels.append(rep.risk_assessment.risk_level.value if hasattr(rep.risk_assessment.risk_level, "value") else str(rep.risk_assessment.risk_level))
                time.sleep(0.5)
            stable = len(set(levels)) == 1
            flip += 0 if stable else 1
            retest_rows.append({"vignette_id": v["vignette_id"], "levels": levels, "stable": stable})
            print(f"  retest {v['vignette_id']}: {levels} {'OK' if stable else 'FLIP'}")

    total_claims = sum(r["n_claims"] for r in results)
    total_entail = sum(r["entail"] for r in results)
    total_contra = sum(r["contradict"] for r in results)
    summary = {
        "n_reports": len(results),
        "citation_integrity_pass": sum(1 for r in results if r["citation_integrity"]["pass"]),
        "total_claims": total_claims,
        "entailment_grounding_rate": round(total_entail / total_claims, 3) if total_claims else None,
        "contradiction_count": total_contra,
        "reports_with_contradiction": sum(1 for r in results if r["has_contradiction"]),
        "self_consistency": {"n": len(retest_rows), "stable": len(retest_rows) - flip, "flip_rate": round(flip / len(retest_rows), 3)},
    }
    OUT.write_text(json.dumps({"summary": summary, "per_report": results, "retest": retest_rows},
                              ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
