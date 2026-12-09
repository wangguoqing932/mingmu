# -*- coding: utf-8 -*-
"""审计六轮第 3 条：rules.yaml 已核验引文批量导入引用池（领域文献）。

来源：outputs/citation_verification_report.json（Phase 3 在线核验记录，
verified=26 / report_ok=11 / retracted=0）。逐条导入为池条目：
  - status=verified → cross_verified=true（Phase 3 双源在线核验记录）
  - status=report_ok → cross_verified=true + type=regulatory_document（权威报告/标签，
    按 kuku Rule 4b 精神以注册机构/官方 URL 为准）
  - 撤稿记录（retracted>0）→ 拒绝入池
并复用 normalize_entry 守卫。不重新联网（Phase 3 已核验，指挥官确认可直接复用）。
输出: 合并进 outputs/paper/citation_pool.json
用法: python scripts/import_domain_citations.py
"""
from __future__ import annotations

import io
import json
import re
import sys
from pathlib import Path

ROOT = Path(".").resolve()
if not getattr(sys.stdout, "_mingmu_wrapped", False):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)
    sys.stdout._mingmu_wrapped = True


def normalize_doi(doi: str) -> str | None:
    if not doi:
        return None
    doi = doi.strip()
    if doi.startswith("http"):
        doi = doi.split("doi.org/")[-1]
    return doi or None


def main() -> int:
    pool_path = ROOT / "outputs/paper/citation_pool.json"
    rep_path = ROOT / "outputs/citation_verification_report.json"
    pool = json.loads(pool_path.read_text(encoding="utf-8"))
    rep = json.loads(rep_path.read_text(encoding="utf-8"))

    existing_ids = {e["pool_id"] for e in pool["entries"]}
    existing_keys = {(e.get("pmid"), e.get("doi")) for e in pool["entries"]}

    imported, skipped_dup, skipped_status = [], [], []
    for rule in rep.get("rules", []):
        rid = rule.get("id", "unknown")
        for idx, cit in enumerate(rule.get("citations", [])):
            raw = cit.get("raw", {}) or {}
            status = cit.get("status") or cit.get("verification_status")
            if status == "retracted":
                skipped_status.append(f"{rid}/{idx}")
                continue
            ref = str(raw.get("ref", ""))
            stype = raw.get("source_type", "unknown")
            pmid, doi, url = None, None, None
            m = __import__("re").search(r"PMID[:\s]?(\d+)", ref, re.IGNORECASE)
            if m:
                pmid = m.group(1)
            m = __import__("re").search(r"(10\.\d{4,}/[^\s<]+)", ref)
            if m:
                doi = normalize_doi(m.group(1).rstrip("."))
            m = __import__("re").search(r"<(https?://[^>]+)>", ref)
            if m:
                url = m.group(1)
            if (pmid, doi) in existing_keys and (pmid or doi):
                skipped_dup.append(f"{rid}/{idx}")
                continue

            pid = f"POOL-domain-{rid}-{idx}"
            if pid in existing_ids:
                continue
            # 描述字段：ref 去掉标识符后的可读部分
            desc = __import__("re").sub(r"<https?://[^>]+>|PMID[:\s]?\d+|DOI[:\s]?[^\s<]+", "", ref)
            desc = __import__("re").sub(r"\s+", " ", desc).strip(" ;,<>")[:160]
            entry = {
                "pool_id": pid, "section": f"3.2/rules/{rid}",
                "title": desc or f"{stype} citation for rule {rid}",
                "year": None, "venue": {"guideline": "Clinical guideline",
                                         "label": "Regulatory label",
                                         "pubmed": "Journal article"}.get(stype, stype),
                "doi": doi, "pmid": pmid, "url": url,
                "type": "regulatory_document" if status == "report_ok" else "journal_article",
                "rule_id": rid,
                "cross_verified": status in ("verified", "report_ok"),
                "verification_provenance": f"phase3_online_verification ({status})",
                "sources": ["phase3-citation-verification-report"],
                "is_retracted": False,
            }
            pool["entries"].append(entry)
            existing_ids.add(pid)
            imported.append(pid)

    # 统一守卫
    try:
        sys.path.insert(0, str(ROOT / "scripts"))
        from build_citation_pool import normalize_entry
        pool["entries"] = [normalize_entry(e) for e in pool["entries"]]
    except Exception as e:  # noqa: BLE001
        print(f"[warn] normalize 守卫未生效: {e}")

    pool["domain_import"] = {
        "imported": len(imported), "skipped_duplicates": len(skipped_dup),
        "skipped_retracted": len(skipped_status),
        "provenance": "outputs/citation_verification_report.json (Phase 3 online verification, SHA 7d4e9406)",
    }
    pool_path.write_text(json.dumps(pool, ensure_ascii=False, indent=2), encoding="utf-8")

    n_cv = sum(1 for e in pool["entries"] if e.get("cross_verified"))
    print(f"[import] 导入 {len(imported)} 条领域引文 | 跳过重复 {len(skipped_dup)} | 撤稿拒入 {len(skipped_status)}")
    print(f"[pool] 总条目 {len(pool['entries'])}，其中 cross_verified {n_cv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
