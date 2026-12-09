# -*- coding: utf-8 -*-
"""审计八轮：域内条目格式清理（第二/三/四档）。

1. title 去除 rules.yaml 切分残留（行首 "| | " 管道符）
2. year=null 且有 DOI 的条目 → Crossref 批量回填年份
3. POOL-decide-ai 补 venue（Nature Medicine）
4. 池级标注：26 条域内引文的呈现方式（7_8 规则引文附表）与核验复用依据
幂等：可重复运行。
"""
from __future__ import annotations

import io
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(".").resolve()
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)
MAILTO = "mingmu-audit@example.org"


def crossref_year(doi: str) -> int | None:
    try:
        url = f"https://api.crossref.org/works/{urllib.parse.quote(doi)}?mailto={MAILTO}"
        req = urllib.request.Request(url, headers={"User-Agent": f"mingmu-pool/1.0 (mailto:{MAILTO})"})
        with urllib.request.urlopen(req, timeout=20) as r:
            d = json.loads(r.read().decode("utf-8"))
        return ((d.get("message", {}).get("issued", {}).get("date-parts") or [[None]])[0][0])
    except Exception:  # noqa: BLE001
        return None


def clean_title(t: str) -> str:
    t = re.sub(r"^(?:\|\s*)+", "", (t or "").strip())   # 行首管道符残留
    return re.sub(r"\s+", " ", t).strip(" |,;")


def main() -> int:
    pool_path = ROOT / "outputs/paper/citation_pool.json"
    pool = json.loads(pool_path.read_text(encoding="utf-8"))

    n_title = n_year = n_lookup_fail = 0
    for e in pool["entries"]:
        if e["pool_id"].startswith("POOL-domain-"):
            t0 = e.get("title") or ""
            t1 = clean_title(t0)
            if t1 != t0:
                e["title"] = t1
                n_title += 1
            if e.get("year") is None and e.get("doi"):
                y = crossref_year(e["doi"])
                time.sleep(0.25)
                if y:
                    e["year"] = y
                    n_year += 1
                else:
                    n_lookup_fail += 1

    for e in pool["entries"]:
        if e["pool_id"] == "POOL-decide-ai" and not e.get("venue"):
            e["venue"] = "Nature Medicine"
            e["year"] = e.get("year") or 2022

    pool["domain_import"]["title_residue_cleaned"] = n_title
    pool["domain_import"]["year_backfilled"] = n_year
    pool["domain_import"]["year_backfill_failed"] = n_lookup_fail
    pool["domain_import"]["presentation"] = ("7_8 组装时以「规则引文附表（rule citations appendix）」呈现，"
                                             "按 rule_id 分组挂到规则表；核验依据=Phase 3 在线核验"
                                             "（复用依据已注明，投稿前可按期刊要求更新核验日期）")
    pool["domain_import"]["verification_reuse_note"] = ("verification provenance = Phase 3 online verification "
                                                        "report (multi-source); re-verification date can be "
                                                        "refreshed pre-submission if the journal requires")

    pool_path.write_text(json.dumps(pool, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[polish] title 清理 {n_title} | year 回填 {n_year}（失败 {n_lookup_fail}）| decide-ai venue 补齐")
    null_year = [e["pool_id"] for e in pool["entries"] if e["pool_id"].startswith("POOL-domain-") and not e.get("year")]
    if null_year:
        print(f"[warn] 仍缺 year: {null_year}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
