# -*- coding: utf-8 -*-
"""解析 CNKI 导出题录 → 结构化 JSONL（明目 · 中文证据链 step 1/2）。

输入: data/raw/cnki_exports/*.txt（知网"文献管理中心→导出参考文献"GB/T 7714 风格，
      混合 [J]/[D]/[C]/[N] 条目，支持含摘要导出）
输出: data/processed/cnki_records.jsonl（每行一条题录，未去重）+ 控制台统计

字段: rec_id, file, batch_topic, seq, authors, title, doc_type, venue, year,
      volume, issue, pages, doi, abstract(如有), raw
用法: .venv/Scripts/python.exe scripts/parse_cnki_exports.py
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "raw" / "cnki_exports"
OUT = ROOT / "data" / "processed" / "cnki_records.jsonl"

RE_REC = re.compile(r"^\[(\d+)\]\s*(.+)$")
RE_TYPE = re.compile(r"\s*\[([JDCNMR])(?:/OL)?\]\s*")
RE_DOI = re.compile(r"DOI:\s*(10\.[^\s.]+(?:\.[^\s.]+)*?)\s*\.?\s*$")
RE_JOURNAL = re.compile(
    r"^(?P<venue>[^,]+(?:\([^)]*\)[^,]*)?),\s*(?P<year>\d{4})\s*(?:,\s*(?P<vol>\d+))?"
    r"\s*(?:\((?P<issue>[^)]*)\))?\s*:\s*(?P<pages>[^.]*)\.?\s*$"
)
RE_THESIS = re.compile(r"^(?P<venue>[^,]+),\s*(?P<year>\d{4})\.?\s*$")
ABSTRACT_MARK = re.compile(r"摘要[:：]\s*(.+)$", re.DOTALL)


def split_authors_title(seg: str) -> tuple[list[str], str]:
    m = re.match(r"^([^.]{1,120}?)\.\s*(.+)$", seg)  # 兼容"等.Title"无空格变体（浏览器提取格式）
    if not m:
        return [], seg.strip()
    authors_raw, title = m.group(1), m.group(2).strip()
    if len(authors_raw) > 90 or not re.search(r"[,\u4e00-\u9fff,]", authors_raw):
        return [], seg.strip()
    authors = [a.strip() for a in re.split(r"[,，]", authors_raw) if a.strip()]
    return authors, title


def parse_line(idx: int, body: str, file: str, topic: str) -> dict:
    body = re.sub(r"^\[\d+\]\s*", "", body)  # 剥离序号前缀，防污染 title/authors
    rec = {"rec_id": f"{file}::{idx}", "file": file, "batch_topic": topic, "seq": idx,
           "authors": [], "title": "", "doc_type": "", "venue": "", "year": "",
           "volume": "", "issue": "", "pages": "", "doi": "", "abstract": "", "raw": body}
    tail_m = RE_TYPE.split(body, maxsplit=1)
    if len(tail_m) < 3:
        rec["parse_error"] = "no [J/D/C] marker"
        return rec
    rec["doc_type"] = {"J": "journal", "D": "thesis", "C": "conference", "N": "news",
                       "M": "monograph", "R": "report"}.get(tail_m[1], "other")
    authors, title = split_authors_title(tail_m[0].strip())
    rec["authors"], rec["title"] = authors, title

    tail = tail_m[2].strip()
    doi_m = RE_DOI.search(tail)
    if doi_m:
        rec["doi"] = doi_m.group(1)
        tail = tail[: doi_m.start()].rstrip().rstrip(".")
    abs_m = ABSTRACT_MARK.search(tail)
    if abs_m:
        rec["abstract"] = abs_m.group(1).strip()
        tail = tail[: abs_m.start()].rstrip()

    # [J/OL] 预清洗：引用日期括号与 URL 会干扰 journal tail 匹配
    tail = re.sub(r"\[\d{4}-\d{2}-\d{2}\]", "", tail)
    tail = re.sub(r"https?://\S+", "", tail).rstrip(". ")

    if rec["doc_type"] == "journal":
        jm = RE_JOURNAL.match(tail)
        if jm:
            rec["venue"] = (jm.group("venue") or "").strip(". ")
            rec["year"] = jm.group("year") or ""
            rec["volume"] = jm.group("vol") or ""
            rec["issue"] = jm.group("issue") or ""
            rec["pages"] = (jm.group("pages") or "").strip()
        else:
            # 兜底：科普/日报型期刊尾 "venue, YYYY-MM-DD." 或 "venue, YYYY."
            dm = re.match(r"^(?P<venue>[^,]+),\s*(?P<year>\d{4})(?:-\d{2}-\d{2})?\.?\s*$", tail)
            if dm:
                rec["venue"] = (dm.group("venue") or "").strip(". ")
                rec["year"] = dm.group("year") or ""
            else:
                rec["parse_error"] = "journal tail unmatched"
    else:
        tm = RE_THESIS.match(tail)
        if tm:
            rec["venue"] = (tm.group("venue") or "").strip(". ")
            rec["year"] = tm.group("year") or ""
    return rec


def main(src_dir: Path | None = None, out_path: Path | None = None) -> None:
    src = src_dir or SRC
    out = out_path or OUT
    out.parent.mkdir(parents=True, exist_ok=True)
    files = sorted(src.glob("*.txt")) if src.exists() else []
    if not files:
        print(f"[parse] no exports in {src} — 等待手动导出文件（见 docs/cnki_batch_matrix.md）")
        return
    all_recs, bad = [], 0
    for f in files:
        topic = f.stem.replace("cnki_", "").replace("_", " ")
        lines = f.read_text(encoding="utf-8", errors="ignore").splitlines()
        body, idx = "", 0
        for ln in lines + [""]:
            if RE_REC.match(ln.strip()):
                if body:
                    idx += 1
                    all_recs.append(parse_line(idx, body.strip(), f.name, topic))
                body = ln.strip()
            elif ln.strip():
                body += " " + ln.strip()  # 续行（摘要/换行）
        if body:  # 尾部 flush：最后一条记录没有"下一条边界"
            idx += 1
            all_recs.append(parse_line(idx, body.strip(), f.name, topic))
        print(f"[parse] {f.name}: {idx} records")
    with out.open("w", encoding="utf-8") as fh:
        for r in all_recs:
            if r.get("parse_error"):
                bad += 1
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    titles_ok = sum(1 for r in all_recs if r["title"])
    print(f"\n[done] files={len(files)} records={len(all_recs)} title_ok={titles_ok} parse_error={bad}")
    print(f"       -> {out}")


if __name__ == "__main__":
    import argparse

    _ap = argparse.ArgumentParser()
    _ap.add_argument("--src", default=None, help="导出目录（缺省 data/raw/cnki_exports）")
    _ap.add_argument("--out", default=None, help="输出 JSONL（缺省 data/processed/cnki_records.jsonl）")
    _a = _ap.parse_args()
    main(Path(_a.src) if _a.src else None, Path(_a.out) if _a.out else None)
