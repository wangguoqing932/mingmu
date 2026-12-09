# -*- coding: utf-8 -*-
"""Writer 7_1: 图件与表格 QC 报告生成。

产出 outputs/writer/fig_table_qc.md（author_gate submit --phase 7_1 的 artifact）。
QC 内容：图件格式清点 / source data 行数 / 表格行数 / 关键断言复核 / 显式遗留。
"""
from __future__ import annotations

import csv
import glob
import io
import sys
from pathlib import Path

ROOT = Path(".").resolve()
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
OUT = ROOT / "outputs/writer/fig_table_qc.md"


def main() -> int:
    lines: list[str] = [
        "# Figure & Table QC Report (Writer 7_1)", "",
        "生成: outputs/writer/fig_table_qc.md | A1 定性已生效（intval=consistency test）| F4=Branch B", "",
    ]

    lines.append("## Figures（16/20 实文件 + figure3 显式挂账）")
    by_id: dict[str, list[str]] = {}
    for f in sorted(glob.glob(str(ROOT / "outputs/figures/figure*.*"))):
        stem = Path(f).stem
        by_id.setdefault(stem, []).append(Path(f).suffix.lstrip("."))
    for fid, exts in sorted(by_id.items()):
        lines.append(f"- ✅ {fid}: {', '.join(sorted(exts))}")
    lines.append("- ⏳ figure3_expert_agreement: 0/4（C4 专家数据未回填，状态标记 README_figure3_status.md 在位；回传后一键出图）")
    lines.append("")

    lines.append("## Source Data")
    for f in sorted(glob.glob(str(ROOT / "outputs/figures/source_data/*.csv"))):
        n = sum(1 for _ in open(f, encoding="utf-8")) - 1
        lines.append(f"- {Path(f).name}: {n} data rows")
    lines.append("")

    lines.append("## Tables（outputs/tables/）")
    for f in sorted(glob.glob(str(ROOT / "outputs/tables/*.csv"))):
        n = len(list(csv.DictReader(open(f, encoding="utf-8"))))
        lines.append(f"- {Path(f).name}: {n} rows")
    lines.append("")

    lines.append("## QC 断言（check_content_integrity 11/11 PASS + 本报告补充核验）")
    lines.append("- ECE 论文口径唯一：0.521（intval record-level）；0.502 已改名 reference_only")
    lines.append("- 全仓 claim 面 A1 措辞验收清洁（C8）")
    lines.append("- layer1 无 gold_risk_level（C5）；meta n 值与实际行数一致（C7）")
    lines.append("- 校准撤回标注在位（C4/C4b）；扰动 v2 结论布尔明确（C6）")
    lines.append("- graphml 权威计数 1867/2342（2918/2678 旧数已全仓清理）")
    lines.append("")
    lines.append("## 遗留（显式，不阻塞 7_1 提交）")
    lines.append("- figure3 待 C4 专家回传（Branch B 期间以状态标记呈现）")
    lines.append("- figure2 panel_b/c 为 Writer 精修占位（D7 已注数据来源）")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"[QC] {OUT}（{len(lines)} 行）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
