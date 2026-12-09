"""Extract, per section file, the phrases the revision gate requires from that file.

A compression pass must not delete these: each one is a qualifier a reviewer demanded.
Giving the compression subagents the exact list turns "condense without losing meaning"
into a checkable instruction instead of an aspiration.

Writes docs/review_2026_12/compression/KEEP_STRINGS.md and prints a per-file word budget.

Run from the project root:
    .venv\\Scripts\\python.exe -X utf8 scripts/extract_keep_strings.py
"""
from __future__ import annotations

import io
import json
import re
import sys
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)

ROOT = Path(".").resolve()
OUT = ROOT / "docs/review_2026_12/compression"

# file -> (current words, target words). Springing from the measured distribution:
# 3.8 and Discussion carry most of the redundancy; the qualifier-dense sections
# (2.5.1, 3.4) get a smaller cut because removing their content would fail the gate.
BUDGETS: dict[str, tuple[int, int]] = {
    "outputs/paper/sections/introduction.md": (771, 520),
    "outputs/paper/sections/methods.md": (2663, 1900),
    "outputs/paper/sections/results.md": (3012, 2050),
    "outputs/paper/sections/discussion.md": (1547, 1000),
    "outputs/paper/figure_legends.md": (1319, 900),
}

# The phrases the gate looks for, mapped to the file they must survive in.
# These are extracted from gate_review_revision.py's own requirement table so the two
# cannot drift; the list below is that table, restated with the reviewer reference.
REQUIRED: dict[str, list[tuple[str, str]]] = {
    "outputs/paper/sections/introduction.md": [
        ("ophthalmology-specialised", "R3-M18 narrowed novelty claim"),
        ("Europe PMC", "R3-M18 multi-database search"),
        ("Crossref", "R3-M18 multi-database search"),
    ],
    "outputs/paper/sections/methods.md": [
        ("bibliographic", "R1-4 Chinese corpus is metadata-level"),
        ("wilson", "R2-3 small-sample intervals"),
        ("provisional", "reference standard is provisional"),
        ("food-disease", "R3-M6 IOP-physiology rules distinguished from FDI"),
        ("2.5.1", "R1-2 reference-standard construction in Methods"),
        ("decide-ai", "R1-2 DECIDE-AI alignment"),
        ("revision authority", "R2-5 / R3-M10 arbiter description"),
        ("473", "R1-10 / R2-4 coverage"),
        ("8,246", "R1-10 / R2-4 coverage"),
        ("35 of 133", "R2-4 flag coverage"),
        ("grade d", "R2-1 green-tea evidence downgrade"),
        ("murine", "R2-1 green-tea murine study"),
        ("cell-culture", "R2-1 green-tea cell study"),
        ("route", "R3-M5 administration route"),
        ("oral", "R3-M5 oral vs topical"),
        ("evidence strength", "R3-M7 severity != evidence strength"),
        ("no seniority", "R3-M12 panel qualification gap"),
        ("author referral", "R3-M12 recruitment process"),
    ],
    "outputs/paper/sections/results.md": [
        ("three under-warnings", "R2-8 corrected under-warning count"),
        ("0.806", "R2-8 corrected per-run floor"),
        ("0.458", "R1-7 ECE decomposition"),
        ("catalogue-derived reference", "R1-3 reference provenance"),
        ("not externally verified", "R1-3 reference provenance"),
        ("by construction", "R2-6 component-test framing"),
        ("asymmetric", "R1-5 fairness caveat"),
        ("not deployed", "R1-6/R1-8 calibration not deployed"),
        ("remediation", "R2-3/R3-M3 turmeric is a development case"),
        ("unevaluated", "R2-4 unflagged pairs are unevaluated"),
        ("155/155", "R1-9 decoupling proof"),
        ("every one of the 15", "R2-5 arbiter harm on catalogue pairs"),
        ("1 of the 7", "R2-2/R3-M13 clinician sensitivity analysis"),
        ("wilson", "R2-3 small-sample interval"),
        ("absence of", "R3-M8 label absence != absence of interaction"),
        ("limitation", "R1-12 limitation cross-reference"),
    ],
    "outputs/paper/sections/discussion.md": [
        ("lexicomp", "R3-M17 commercial databases named"),
        ("adjudicat", "R2-2/R3-M2 no adjudicated standard"),
        ("independent external", "R3-M1 no independent cohort"),
        ("deployable default", "R3-M10 rule-only as default"),
        ("5.7%", "R3-M11 coverage implication"),
        ("bibliographic", "R1-4 corpus cap"),
        ("not deployed", "R1-8 calibration not deployed"),
        ("0.458", "R1-7 ECE decomposition"),
        ("asymmetric", "R1-5 fairness caveat"),
    ],
    "outputs/paper/figure_legends.md": [
        ("figure1_", "R2-8 file mapping"),
        ("figure5_", "R2-8 file mapping"),
        ("0.806", "R2-8 corrected per-run floor"),
        ("catalogue-derived", "R1-3 provenance in legends"),
    ],
}


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)

    lines = ["# 压缩时不得删除的必需措辞", ""]
    lines.append("> 由 `scripts/extract_keep_strings.py` 从修订校验脚本的要求表生成。")
    lines.append("> 每条都是某位审稿人要求的限定语；删掉即触发校验失败。")
    lines.append("")
    total_now = total_target = 0

    for path, (now, target) in BUDGETS.items():
        p = ROOT / path
        text = p.read_text(encoding="utf-8") if p.exists() else ""
        low = text.lower().replace("\u2013", "-").replace("\u2014", "-")
        actual = len(text.split())
        total_now += actual
        total_target += target

        lines.append(f"## `{path}`")
        lines.append("")
        lines.append(f"当前 **{actual}** 词 → 目标 **{target}** 词"
                     f"（需删 {max(0, actual - target)} 词，"
                     f"压缩至 {target / max(actual, 1):.0%}）")
        lines.append("")
        lines.append("| 不得删除的措辞 | 对应审稿要求 | 当前是否存在 |")
        lines.append("|---|---|---|")
        for phrase, why in REQUIRED.get(path, []):
            # Normalise whitespace so a phrase broken across a line still counts as present;
            # a compression pass may re-wrap, and that must not read as a deletion.
            present = phrase.lower() in low or " ".join(phrase.lower().split()) in " ".join(low.split())
            lines.append(f"| `{phrase}` | {why} | {'✓' if present else '**缺**'} |")
        lines.append("")

    lines.append("## 全文合计")
    lines.append("")
    lines.append(f"- 五个分节文件当前 **{total_now}** 词，目标 **{total_target}** 词")
    lines.append(f"- 需净删 **{total_now - total_target}** 词（约 {1 - total_target / max(total_now,1):.0%}）")
    lines.append("")
    lines.append("## 压缩纪律")
    lines.append("")
    lines.append("1. **只删冗余，不删限定语。** 上表每条措辞必须原样保留。")
    lines.append("2. **不删数字。** 任何数字（尤其 0.914 / 0.875 / 0.680 / 0.458 / 473 / 8,246 / 155/155）都不得改动或删除。")
    lines.append("3. **不删审稿编号指向的内容。** 若某段是为回应某条意见新增的，压缩可以改句式，不能删论点。")
    lines.append("4. **优先删这些**：重复的论证（同一结论在不同段落出现）、过程性叙述（“we then asked whether…”）、")
    lines.append("   已在表中给出的数字的文字复述、修饰性从句、可合并的相邻短句。")
    lines.append("5. **保留结构**：`##` / `###` 标题层级与顺序不变，装配脚本依赖它们。")
    lines.append("6. **改完必须能装配**：`##` 标题与 `[POOL-` 标记不得破坏。")
    lines.append("")

    (OUT / "KEEP_STRINGS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (OUT / "required_strings.json").write_text(
        json.dumps(REQUIRED, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    (OUT / "budgets.json").write_text(
        json.dumps({"budgets": {k: {"now": n, "target": t} for k, (n, t) in BUDGETS.items()}},
                   ensure_ascii=False, indent=1),
        encoding="utf-8",
    )
    print("[keep] wrote", OUT / "KEEP_STRINGS.md")
    print(f"[keep] {total_now} -> {total_target} words "
          f"(cut {total_now - total_target}, {1 - total_target/total_now:.0%})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
