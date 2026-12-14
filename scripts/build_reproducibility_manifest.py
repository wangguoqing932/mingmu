# -*- coding: utf-8 -*-
"""研究包清单生成：全量交付物 + SHA256 + 复现命令（写入 REPRODUCIBILITY.md）。"""
from __future__ import annotations

import hashlib
import io
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(".").resolve()
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:16]


def size(p: Path) -> str:
    return f"{p.stat().st_size:,} B"




def _words() -> str:
    import re
    txt = (ROOT / "outputs/paper/manuscript.en.md").read_text(encoding="utf-8")
    n = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\u2019\-\u2013]*", txt))
    return f"{n:,}"


def _nrefs() -> int:
    import re
    txt = (ROOT / "outputs/paper/manuscript.en.md").read_text(encoding="utf-8")
    return len(re.findall(r"^\[\d+\]", txt, flags=re.M))


GROUPS = [
    ("手稿 Manuscript", [
        ("outputs/paper/manuscript.en.md", f"英文主稿（投稿/发布用，{_words()} 词，{_nrefs()} 条编号引用）"),
        ("outputs/paper/manuscript.md", "中文全文（逐节镜像，作者审阅版）"),
        ("outputs/paper/figure_legends.md", "图注（双语，图 1–5）"),
        ("outputs/paper/outline.md", "T7.1 大纲（历史存档）"),
        ("outputs/paper/citation_pool.json", "引用池（45 条：8 方法学 + 37 域内；三源核验记录）"),
        ("outputs/paper/citation_order.json", "引用编号映射（正文 [n] ↔ 池条目）"),
        ("outputs/paper/figure_table_qc_report.md", "图件表格 QC 报告（7_1 提交物）"),
    ]),
    ("图表 Figures & Tables", []),
    ("冻结结果 Frozen Results（全部结论的唯一数字来源）", [
        ("outputs/phase5_metrics.json", "主评估：10,835 预测逐方法×数据集×种子指标"),
        ("outputs/phase5_stat_inference.json", "统计推断：McNemar/Holm/bootstrap CI + 设计符合性验收"),
        ("outputs/phase5_ablation.json", "五配置消融（rule_only/rule_kg/kg_only/llm_only/full）"),
        ("outputs/phase5_perturbation_v2.json", "扰动双臂（模板复述落差 0.000 / 字符噪声危险 0）"),
        ("outputs/writer/llm_annotator_agreement.json", "跨厂商注释者一致性（31 项：4/31 精确、κ=0.02、24/31 UNKNOWN；拒识层内容效度 55/61=90.2%，按交付的 predictions 重算：50 high + 5 medium）"),
        ("outputs/phase5_anchored_subset.json", "锚定子集敏感性（128 锚定 case 级 0.773 vs 纯设计 1.000）"),
        ("outputs/phase5_calibration.json", "校准（含 acceptance_retracted=true 撤回标注）"),
        ("outputs/phase5_provenance.json", "全包溯源（逐产物 SHA + 备份链 + 幂等证明）"),
        ("outputs/phase5_f4_decision.json", "专家路线判定快照（Branch B 终态）"),
        ("outputs/crosscut_analysis.json", "横切：ECE/亚组/报警负担/FN-FP 计数"),
        ("outputs/phase5_machine_verification.json", "机器验证（引文完整性/蕴含率）"),
        ("outputs/citation_verification_report.json", "Phase 3 规则引文在线核验（30+11，41 条）"),
        ("outputs/perturbation_noise_predictions.jsonl", "噪声变体逐条预测"),
        ("outputs/ablation_predictions.jsonl", "消融逐条预测"),
        ("outputs/baseline_predictions.jsonl", "主评估逐条预测（10,835 行全布局）"),
        ("outputs/tables/", "目录：表 1/2/3/5/6/7 markdown + 6 个 v3.0 CSV（表 4/8 内嵌正文）"),
    ]),
    ("补充材料 Supplementary", [
        ("docs/manuscript_supplementary/search_protocol.md", "新颖性检索方案（三族检索式+命中数+最近竞品甄别）"),
        ("docs/manuscript_supplementary/future_expert_protocol.md", "专家验证协议（证据-结论一致性审查，投稿后可执行）"),
        ("docs/manuscript_supplementary/journal_recommendation.md", "期刊推荐分析（JAMIA 首推+梯队）"),
        ("docs/manuscript_supplementary/../audits/", "八轮审计归档（AUDIT_FIX 系列）"),
        ("docs/COMMITMENTS_LEDGER.md", "承诺台账（C1–C10 逐条状态）"),
        ("docs/DEV_RUNBOOK.md", "环境与运行纪律（PYTHONUTF8/冻土/真跑纪律）"),
        ("docs/data_sources.md", "数据源清单（五数据集×来源×金标准×n）"),
    ]),
    ("逐条审稿 Multi-perspective Review", [
        ("outputs/paper/审稿报告_多方位合议_20261009.md", "四审稿人合议报告（NEJM/JAMA/BMJ×NM/Lancet 全文）"),
    ]),
]

repro = """## 复现命令（自顶向下全链）

环境：Windows + Python 3.10.4（.venv）；所有命令前 `set PYTHONUTF8=1`。
LLM 依赖：主通道 = 智谱 GLM-5.3-flash（bigmodel coding 端点，.env 三行：DEEPSEEK_BASE_URL/DEEPSEEK_API_KEY/LLM_CHAT_MODEL）；
冻结评估（10,835 预测）产出时通道为 DeepSeek-v4.1-flash（Command Code 网关，已停用）——
规则层无 LLM（消融 rule_only≈full），通道更换不改变规则层判定，仅 ±1 级仲裁与解释层。

```bat
:: 0) 环境自检
.venv\\Scripts\\python.exe -m pytest tests/ -q

:: 1) 规则引文核验（Phase 3 已冻结）：脚本不随包交付，直接使用冻结产物
::    outputs/citation_verification_report.json（76,154 B，SHA-256 dfe522342818cc10…；rules_yaml_sha256=aea7e227…；16 规则 / 41 引文）

:: 2) 主评估（LLM 依赖；10,835 预测，~4h）；绝不能就地写冻结的 baseline_predictions.jsonl
.venv\\Scripts\\python.exe scripts/run_phase5_eval.py --full --workers 4 --out outputs/phase5_repro_predictions.jsonl

:: 3) 统计推断（纯本地）
.venv\\Scripts\\python.exe scripts/stat_inference.py

:: 4) 消融（rule_only/rule_kg 本地；kg_only 经 LightRAG 查询）
.venv\\Scripts\\python.exe scripts/run_ablation.py --resume

:: 5) 扰动（LLM 依赖）
.venv\\Scripts\\python.exe scripts/run_perturbation_v2.py --fresh
.venv\\Scripts\\python.exe scripts/run_perturbation_noise.py --fresh

:: 6) 注释者一致性（LLM 依赖，GLM 跨厂商）
.venv\\Scripts\\python.exe scripts/run_llm_annotator_agreement.py --fresh

:: 7) 校准（dev 拟合 → intval 应用；产物含撤回标注）
.venv\\Scripts\\python.exe scripts/run_calibration.py

:: 8) 表格 + 图 + 组装（纯本地）
.venv\\Scripts\\python.exe scripts/generate_tables.py
.venv\\Scripts\\python.exe scripts/generate_figure_source_data.py
.venv\\Scripts\\python.exe scripts/figures_v2.py
.venv\\Scripts\\python.exe scripts/assemble_manuscript.py
.venv\\Scripts\\python.exe scripts/rebuild_figure2_data.py
.venv\\Scripts\\python.exe scripts/rebuild_tables_v24b.py
.venv\\Scripts\\python.exe scripts/build_submission_pkg_local.py

:: 9) 三检（必须全绿；polish_bilingual 为仓库外写作检查，不随包交付，此处不再调用）
.venv\\Scripts\\python.exe scripts/check_content_integrity.py
.venv\\Scripts\\python.exe -m pytest tests/ -q
```

断言基线（当前冻结值，重跑后必须复现）：
图 6/6 · 表 8/8 · [POOL- 残留 0 · 提交稿 0 ·
conformance 0.923 · 拒识 100% · 特异度 100% · 消融 rule_only 0.927 ·
扰动落差 0.000/危险 0 · 注释者 4/31（κ=0.02） · ECE raw 0.680 → 交叉验证 logistic 校准 0.082。
"""


def main() -> int:
    md = [
        "# 明目研究包 · 清单与复现指南（REPRODUCIBILITY）",
        "",
        f"生成：{datetime.now().strftime('%Y-%m-%d %H:%M')} ｜ 哈希与大小：本次生成时按当前交付树逐条重算 ｜ "
        f"评估态规则 SHA {sha(ROOT / 'reviewer_package/rules/configs_rules.yaml')}…"
        "（`reviewer_package/rules/configs_rules.yaml`，产出 2026-10-22 结果） ｜ "
        f"交付态规则 SHA {sha(ROOT / 'configs/rules.yaml')}…"
        "（`configs/rules.yaml` / `reviewer_package/rules/rules_shipped.yaml`，16 规则 / 41 引文；"
        "索引按 v2.2 快照 7d4e9406 构建） ｜ "
        "评估通道：2026-10-22 报告的仲裁/完整系统运行未在冻结文件中记录端点（注释者为 GLM-5.3-flash）；"
        "仅 v2.2 基线账本记录 DeepSeek-v4.1-flash（冻结）",
        "",
        "## 包结构（SHA256 前 16 位）",
        "",
    ]
    for title, items in GROUPS:
        md.append(f"### {title}")
        md.append("")
        for path, desc in items:
            p = ROOT / path
            if p.is_dir():
                n = sum(1 for _ in p.glob("*"))
                md.append(f"- **{path}/** — {desc}（{n} 个文件）")
            elif p.exists():
                md.append(f"- **{path}** — `{sha(p)}` · {size(p)} · {desc}")
            else:
                md.append(f"- ⚠ **{path}** — 缺失")
        md.append("")

    md.append("### 图件明细（5 图 × 4 格式 + 源数据）")
    md.append("")
    for f in sorted(glob_gt := (ROOT / "outputs/figures").glob("figure*.*")):
        md.append(f"- {f.name} — `{sha(f)}` · {size(f)}")
    md.append("")
    for f in sorted((ROOT / "outputs/figures/source_data").glob("*.csv")):
        md.append(f"- source_data/{f.name} — `{sha(f)}`")

    md.append("")
    md.append(repro)

    out = ROOT / "REPRODUCIBILITY.md"
    out.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"[write] {out}（{len(md)} 行）")

    # 校验组完整性
    missing = []
    for title, items in GROUPS:
        for path, _ in items:
            if not (ROOT / path).exists():
                missing.append(path)
    print(f"[完整性] 缺失文件: {missing if missing else '无'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
