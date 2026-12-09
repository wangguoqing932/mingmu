# -*- coding: utf-8 -*-
"""AAO PPP 指南 PDF 下载（可复现，直连 + 浏览器 UA，无需代理；实测 2026-10-07）。

下载 Preferred Practice Pattern 免费开放集全文 PDF。
规则：HTML 200 必有 /Assets 全文 PDF；HTML 500 即会员墙（勿试）。
"""
from __future__ import annotations

import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "data" / "processed" / "guidelines"

UA = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}

PPPS = {
    # 只抓本项目域内指南；其余免费集（AMD/DR）如需可加
    "primary-open-angle-glaucoma-ppp": "POAG_PPP",
}


def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for slug, prefix in PPPS.items():
        html = fetch(f"https://www.aao.org/preferred-practice-pattern/{slug}").decode("utf-8", errors="ignore")
        assets = [a for a in re.findall(r'href="(/Assets/[^"]*)"', html) if "literature-searches" not in a and slug.split("-ppp")[0] in a]
        if not assets:
            assets = [a for a in re.findall(r'href="(/Assets/[^"]*)"', html) if "literature-searches" not in a]
        assert assets, f"no asset link for {slug} (HTML 500 = member wall?)"
        url = "https://www.aao.org" + assets[0]
        pdf = fetch(url)
        assert pdf[:4] == b"%PDF", f"not a PDF: {url}"
        out = OUT_DIR / f"{prefix}_{url.rstrip('/').split('-')[-1]}.pdf"
        out.write_bytes(pdf)
        import fitz
        print(f"[ok] {slug}: {out.name} ({len(pdf) // 1024} KB, {len(fitz.open(out))} pages)")


if __name__ == "__main__":
    main()
