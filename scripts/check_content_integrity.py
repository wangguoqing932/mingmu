# -*- coding: utf-8 -*-
"""内容级验收 checker —— 补上 handoff 门禁（只查文件存在/非空）与内容缺陷之间的落差。

断言清单（审计四轮第 2 条 + 项目教训沉淀）:
  C1 figure3 源数据行数 > 0，或状态标记文件存在（显式 pending）
  C2 figure2 源数据 gap 表示完整（关键行无空值 + gap 源 CSV 齐全）
  C3 dataset_summary.csv 的 ground_truth_method 与各 dataset.meta.json 一致
  C4 被撤回指标不被当结论引用（acceptance_retracted + D4 含撤回声明 + 0.027 仅出现在撤回语境）
  C5 layer1 拒识层不得含 gold_risk_level 字段（A1 同源防线）
  C6 扰动 v2 结论文件存在且 overall_pass 布尔明确
  C7 全部 dataset.meta.json 的 n 值与实际数据行数一致
  C8 措辞验收：claim 面 grep "internal validation" 无残留
  C13 稿件小节编号唯一性（两版 manuscript）

用法: python scripts/check_content_integrity.py   （exit 0 = 全过）
"""
from __future__ import annotations

import csv
import io
import json
import sys
from pathlib import Path

ROOT = Path(".").resolve()
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

results: list[tuple[bool, str]] = []


def check(ok: bool, name: str, detail: str = "") -> None:
    results.append((ok, name + (f" — {detail}" if detail else "")))


def main() -> int:
    src = ROOT / "outputs/figures/source_data"

    # C1 figure3（v2.4 仲裁行为面板）：transitions 非空且 changes_per_run 恰 5 行
    fig3 = list(csv.DictReader(open(src / "figure3_arbiter_transitions.csv", encoding="utf-8"))) \
        if (src / "figure3_arbiter_transitions.csv").exists() else []
    fig3_per_run = list(csv.DictReader(open(src / "figure3_changes_per_run.csv", encoding="utf-8"))) \
        if (src / "figure3_changes_per_run.csv").exists() else []
    check(len(fig3) > 0 and len(fig3_per_run) == 5, "C1 figure3 仲裁行为源数据齐全",
          f"transitions={len(fig3)}, changes_per_run={len(fig3_per_run)}")

    # C2 figure2 subset accuracy 源数据完整；已退役的 gap CSV 不得复活
    sub_csv = src / "figure2_subset_accuracy.csv"
    sub_rows = list(csv.DictReader(open(sub_csv, encoding="utf-8"))) if sub_csv.exists() else []
    need = {(m, s) for m in ("pure_llm", "naive_rag", "lightrag", "full_system")
            for s in ("literature", "registry_scope")}
    got = {(r.get("method"), r.get("subset")) for r in sub_rows}
    check(need <= got and all(str(r.get("accuracy", "")).strip() for r in sub_rows),
          "C2a figure2 subset accuracy 源数据齐全", f"rows={len(sub_rows)}, missing={sorted(need - got)}")
    check(not (src / "figure2_generalization_gap.csv").exists(),
          "C2b 已退役 generalization-gap CSV 不存在", "figure2_generalization_gap.csv")

    # C3 dataset_summary vs meta 一致
    summary = {r["dataset_id"]: r for r in csv.DictReader(open(ROOT / "outputs/tables/dataset_summary.csv", encoding="utf-8"))}
    meta_conflicts = []
    for ds_id in ("dev-guideline-label", "intval-exam-bank", "extval-literature-cases"):
        mp = ROOT / "data/datasets" / ds_id / "dataset.meta.json"
        if not (mp.exists() and ds_id in summary):
            continue
        m = json.loads(mp.read_text(encoding="utf-8"))
        s_gt = summary[ds_id]["ground_truth_method"]
        m_gt = m.get("ground_truth_method", "")
        key = m_gt.split("(")[0].split()[0][:24]
        if key and key not in s_gt:
            meta_conflicts.append(f"{ds_id}: summary='{s_gt[:40]}' vs meta='{m_gt[:40]}'")
    check(not meta_conflicts, "C3 ground_truth_method 摘要与 meta 一致", "; ".join(meta_conflicts))

    # C4 撤回指标不被当结论引用
    cal = json.loads((ROOT / "outputs/phase5_calibration.json").read_text(encoding="utf-8")) \
        if (ROOT / "outputs/phase5_calibration.json").exists() else {}
    retracted = cal.get("acceptance_retracted") is True
    d4_path = ROOT / "outputs/methods_disclosure_notes.md"
    d4 = d4_path.read_text(encoding="utf-8") if d4_path.exists() else ""
    has_retraction_note = ("撤回" in d4) and ("0.027" in d4)
    check(retracted and has_retraction_note, "C4 撤回指标已标注且披露含撤回声明",
          f"retracted={retracted}, D4_note={has_retraction_note}")
    # 段落级判定：含 0.027 的段落必须同时含撤回/否定语境词
    bad_claim = []
    for para in d4.split("\n\n"):
        if "0.027" in para and not any(w in para for w in ("撤回", "retracted", "假象", "无信息量", "不是", "RETRACTED", "曾")):
            bad_claim.append(para[:60])
    check(not bad_claim, "C4b 披露中 0.027 仅出现于撤回语境", f"bad_paragraphs={len(bad_claim)}")

    # C5 layer1 拒识层不得含 gold_risk_level（A1 防线）
    l1_bad = 0
    l1p = ROOT / "data/datasets/extval-literature-cases/cases.jsonl"
    for l in l1p.read_text(encoding="utf-8").splitlines():
        if l.strip() and "gold_risk_level" in json.loads(l):
            l1_bad += 1
    check(l1_bad == 0, "C5 layer1 无 gold_risk_level 字段", f"bad={l1_bad}")

    # C6 扰动 v2 有明确结论
    pv2 = json.loads((ROOT / "outputs/phase5_perturbation_v2.json").read_text(encoding="utf-8")) \
        if (ROOT / "outputs/phase5_perturbation_v2.json").exists() else {}
    check(isinstance(pv2.get("overall_pass"), bool), "C6 扰动 v2 overall_pass 为明确布尔",
          f"value={pv2.get('overall_pass')}")

    # C7 meta n 值与实际行数一致（extval 共享 meta：各文件对应不同键）
    n_bad = []
    for ds, rel, key in [
            ("dev", "dev-guideline-label/cases.jsonl", "n_cases"),
            ("intval", "intval-exam-bank/cases.jsonl", "n_items"),
            ("layer1", "extval-literature-cases/cases.jsonl", "n_cases"),
            ("negval", "extval-literature-cases/negval.jsonl", "n_cases_negative"),
            ("inscope", "extval-literature-cases/cases_inscope.jsonl", "n_cases_inscope")]:
        mp = ROOT / "data/datasets" / Path(rel).parent / "dataset.meta.json"
        dp = ROOT / "data/datasets" / rel
        if not (mp.exists() and dp.exists()):
            continue
        m = json.loads(mp.read_text(encoding="utf-8"))
        actual = sum(1 for l in dp.read_text(encoding="utf-8").splitlines() if l.strip())
        claimed = m.get(key)
        if claimed is not None and int(claimed) != actual:
            n_bad.append(f"{ds}: meta={claimed} actual={actual}")
    check(not n_bad, "C7 meta n 值与实际行数一致", "; ".join(n_bad))

    # C7b 组装稿池标记残留断言（审计八轮第 5 条）
    ms = ROOT / "outputs/paper/manuscript.md"
    if ms.exists():
        ms_text = ms.read_text(encoding="utf-8")
        residue = ms_text.count("[POOL-")
        check(residue == 0, "C7b 组装稿无 [POOL- 内部标记残留", f"count={residue}（7_8 必须转为编号引用）")
    else:
        check(True, "C7b 组装稿未生成（7_8 前，跳过）")

    # C8 措辞验收（A1 验收线）—— Python 原生扫描（Windows 无 grep，subprocess 必崩）
    NEEDLE = "internal validation"
    scan_roots = [ROOT / "scripts", ROOT / "app", ROOT / "outputs/tables",
                  ROOT / "outputs/figures/contracts", ROOT / "data/datasets",
                  ROOT / ".planner.config.json"]
    exts = {".py", ".json", ".csv", ".md", ".yaml", ".yml"}
    hits = []
    for base in scan_roots:
        files = [base] if base.is_file() else (sorted(base.rglob("*")) if base.is_dir() else [])
        for f in files:
            if not f.is_file() or f.suffix not in exts:
                continue
            if f.name == "check_content_integrity.py" or "backup" in f.name:
                continue
            try:
                for i, line in enumerate(f.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
                    if NEEDLE in line and "internal_consistency" not in line:
                        hits.append(f"{f.relative_to(ROOT)}:{i}: {line.strip()[:100]}")
            except OSError:
                continue
    for h in hits:
        print(f"        [C8 hit] {h}")
    check(not hits, "C8 措辞面无 'internal validation' 残留", f"hits={len(hits)}")

    # C13 章节编号唯一性（审计九轮：3.8 重复/3.7 跳号属组装残留，文件门此前查不出）
    import re as _re
    num_problems = []
    for mf in ("manuscript.en.md", "manuscript.md"):
        fp = ROOT / "outputs/paper" / mf
        if not fp.exists():
            continue
        seen = {}
        for line in fp.read_text(encoding="utf-8", errors="ignore").splitlines():
            # 取完整编号（2.5 与 2.5.1 是两个不同小节）。旧正则只取前两段，
            # 把合法的子节 2.5.1 误报成 2.5 的重复。
            m = _re.match(r"^#{2,3} (\d+(?:\.\d+)+)[\. ]", line + " ")
            if m:
                num = m.group(1)
                if num in seen:
                    num_problems.append(f"{mf}: {num} 重复（{seen[num]} / {line.strip()[:40]}）")
                seen[num] = line.strip()[:40]
    for pr in num_problems:
        print(f"        [C13 hit] {pr}")
    check(not num_problems, "C13 稿件小节编号无重复", f"问题={len(num_problems)}")

    # C14 题干药物适应症面（2026-10-19：系统用药不得写成"控制眼压"）
    _sys_drugs = ["华法林", "达比加群", "利伐沙班", "阿司匹林",
                  "氯吡格雷", "环孢素", "他克莫司"]
    stem_hits = []
    for rf in ("data/datasets/intval-exam-bank/cases.jsonl",
               "data/expert_report_vignettes.json",
               "docs/expert_review/expert_annotation_app.html"):
        fp = ROOT / rf
        if not fp.exists():
            continue
        t = fp.read_text(encoding="utf-8", errors="ignore")
        for d in _sys_drugs:
            if f"使用{d}控制眼压" in t:
                stem_hits.append(f"{rf}: {d}")
    for h in stem_hits:
        print(f"        [C14 hit] {h}")
    check(not stem_hits, "C14 系统性共病用药无'控制眼压'措辞", f"hits={len(stem_hits)}")

    n_pass = sum(1 for ok, _ in results if ok)
    for ok, msg in results:
        print(f"  [{'PASS' if ok else 'FAIL'}] {msg}")
    print(f"\n[content-integrity] {n_pass}/{len(results)} PASS")
    return 0 if n_pass == len(results) else 1


if __name__ == "__main__":
    _code = 1
    _crashed = False
    try:
        _code = main()
    except Exception:
        _crashed = True
        raise
    finally:
        # 审计四轮教训：单项检查抛异常时已完成结果必须可见（不能整表吞掉）
        if _crashed and results:
            n_pass = sum(1 for ok, _ in results if ok)
            for ok, msg in results:
                print(f"  [{'PASS' if ok else 'FAIL'}] {msg}")
            print("[content-integrity partial]（异常中断，已完成项如下）")
    sys.exit(_code)
