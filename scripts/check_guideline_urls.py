# -*- coding: utf-8 -*-
"""guideline 引文 URL 存在性检查（项目级补丁：kuku 门只验文献类，guideline 类只查格式）。

原理：真实 SPL 页面 HTML 内嵌其 setid；不存在/垃圾 setid 会落到 DailyMed 兜底页
（页面不含该 setid）。对 rules.yaml 每条 guideline 引文：GET URL → 断言响应含
其 setid 且非验证码/错误页。退出码：0 全过 / 1 有幽灵。
"""
from __future__ import annotations

import json
import re
import sys
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
RULES = ROOT / "configs" / "rules.yaml"
HDRS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"}


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers=HDRS)
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read().decode("utf-8", errors="ignore")


def main() -> int:
    rules = yaml.safe_load(RULES.read_text(encoding="utf-8"))["rules"]
    failures = []
    n = 0
    for rule in rules:
        for cit in rule.get("citations") or []:
            if not isinstance(cit, dict) or cit.get("source_type") != "guideline":
                continue
            ref = cit.get("ref", "")
            m = re.search(r"setid=([0-9a-f-]{36})", ref)
            url_m = re.search(r"<(https://dailymed[^>]+)>", ref)
            if not m or not url_m:
                continue  # 非 DailyMed guideline（如 AAO PPP）走另一通道
            setid, url = m.group(1), url_m.group(1)
            n += 1
            try:
                html = fetch(url)
            except Exception as e:
                failures.append((rule["id"], setid, f"fetch-fail: {e}"))
                continue
            ok = setid in html and "verify" not in url
            status = "OK" if ok else "PHANTOM"
            print(f"[{status}] {rule['id']} setid={setid[:18]}..")
            if not ok:
                failures.append((rule["id"], setid, "setid not on page (fallback page)"))
    print(f"\nchecked {n} DailyMed guideline citations | failures={len(failures)}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
