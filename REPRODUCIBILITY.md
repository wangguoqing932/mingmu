# 明目研究包 · 清单与复现指南（REPRODUCIBILITY）

生成：2026-10-22 18:21 ｜ 规则 SHA 9ea0bd41e94bfe49…（索引按 v2.2 快照 7d4e9406 构建） ｜ 评估通道 DeepSeek-v4.1-flash（冻结）；现行系统通道 GLM-5.3-flash

## 包结构（SHA256 前 16 位）

### 手稿 Manuscript

- **outputs/paper/manuscript.en.md** — `5a18986b82d0be9a` · 55,100 B · 英文主稿（投稿/发布用，7,960 词，7 条编号引用）
- **outputs/paper/manuscript.md** — `f9c099bacf2ef0b0` · 45,452 B · 中文全文（逐节镜像，作者审阅版）
- **outputs/paper/figure_legends.md** — `40445f3aaa2f8b25` · 6,948 B · 图注（双语，图 1–5）
- **outputs/paper/outline.md** — `9aae623e6517c80b` · 5,852 B · T7.1 大纲（历史存档）
- **outputs/paper/citation_pool.json** — `c78bf373200fe850` · 30,623 B · 引用池（45 条：8 方法学 + 37 域内；三源核验记录）
- **outputs/paper/citation_order.json** — `5a804ee22011ec17` · 158 B · 引用编号映射（正文 [n] ↔ 池条目）
- **outputs/paper/figure_table_qc_report.md** — `039bc07e05fad3b3` · 2,004 B · 图件表格 QC 报告（7_1 提交物）

### 图表 Figures & Tables


### 冻结结果 Frozen Results（全部结论的唯一数字来源）

- **outputs/phase5_metrics.json** — `4a51310facf09573` · 13,206 B · 主评估：10,835 预测逐方法×数据集×种子指标
- **outputs/phase5_stat_inference.json** — `6cb5158b8b386884` · 2,054 B · 统计推断：McNemar/Holm/bootstrap CI + 设计符合性验收
- **outputs/phase5_ablation.json** — `072e35144173e8bb` · 3,550 B · 五配置消融（rule_only/rule_kg/kg_only/llm_only/full）
- **outputs/phase5_perturbation_v2.json** — `9b97c75558a60f0e` · 633 B · 扰动双臂（模板复述落差 0.000 / 字符噪声危险 0）
- **outputs/writer/llm_annotator_agreement.json** — `a0f28c72e939ab5e` · 5,437 B · 跨厂商注释者一致性（31 项：4/31 精确、κ=0.02、24/31 UNKNOWN；拒识层内容效度 53/61=86.9%）
- **outputs/phase5_anchored_subset.json** — `ffff471cd853a095` · 784 B · 锚定子集敏感性（128 锚定 case 级 0.773 vs 纯设计 1.000）
- **outputs/phase5_calibration.json** — `aafcf440b8d6831c` · 970 B · 校准（含 acceptance_retracted=true 撤回标注）
- **outputs/phase5_provenance.json** — `1148bac7168e13c1` · 1,367 B · 全包溯源（逐产物 SHA + 备份链 + 幂等证明）
- **outputs/phase5_f4_decision.json** — `fe7a0be74ddf1d1b` · 1,098 B · 专家路线判定快照（Branch B 终态）
- **outputs/crosscut_analysis.json** — `bc219cbef00de6d8` · 1,068 B · 横切：ECE/亚组/报警负担/FN-FP 计数
- **outputs/phase5_machine_verification.json** — `53b2ceee5380316c` · 17,589 B · 机器验证（引文完整性/蕴含率）
- **outputs/citation_verification_report.json** — `9cd57aa97f20eb95` · 68,775 B · Phase 3 规则引文在线核验（26+11）
- **outputs/perturbation_noise_predictions.jsonl** — `eb1e6399748da3e9` · 19,356 B · 噪声变体逐条预测
- **outputs/ablation_predictions.jsonl** — `bd55012a0d1ebb20` · 819,120 B · 消融逐条预测
- **outputs/baseline_predictions.jsonl** — `c7e9ff4b462fe07a` · 8,882,236 B · 主评估逐条预测（10,835 行全布局）
- **outputs/tables//** — 目录：表 1–5 markdown + 6 个 v3.0 CSV（14 个文件）

### 补充材料 Supplementary

- **docs/manuscript_supplementary/search_protocol.md** — `17d440d39e93f9c1` · 1,505 B · 新颖性检索方案（三族检索式+命中数+最近竞品甄别）
- **docs/manuscript_supplementary/future_expert_protocol.md** — `193906f47069a003` · 1,996 B · 专家验证协议（证据-结论一致性审查，投稿后可执行）
- **docs/manuscript_supplementary/journal_recommendation.md** — `cd9e3d12f67032e1` · 3,107 B · 期刊推荐分析（JAMIA 首推+梯队）
- **docs/manuscript_supplementary/../audits//** — 八轮审计归档（AUDIT_FIX 系列）（5 个文件）
- **docs/COMMITMENTS_LEDGER.md** — `4bc8026b63d0114a` · 9,549 B · 承诺台账（C1–C10 逐条状态）
- **docs/DEV_RUNBOOK.md** — `2009093db27f26c0` · 2,308 B · 环境与运行纪律（PYTHONUTF8/冻土/真跑纪律）
- **docs/data_sources.md** — `a8a730dd5feb5a42` · 1,170 B · 数据源清单（五数据集×来源×金标准×n）

### 逐条审稿 Multi-perspective Review

- **outputs/paper/审稿报告_多方位合议_20261009.md** — `30fe0e644345f582` · 4,468 B · 四审稿人合议报告（NEJM/JAMA/BMJ×NM/Lancet 全文）

### 图件明细（5 图 × 4 格式 + 源数据）

- figure1_architecture.pdf — `a782fcc5c20e7f71` · 61,535 B
- figure1_architecture.png — `e17294659de0b450` · 206,314 B
- figure1_architecture.svg — `796c793421c94218` · 12,232 B
- figure1_architecture.tiff — `634fd5009db9e378` · 22,635,662 B
- figure2_performance.pdf — `317babbcfce84504` · 67,635 B
- figure2_performance.png — `12f33fe0302927ef` · 467,574 B
- figure2_performance.svg — `324eb34229cb6f8c` · 79,026 B
- figure2_performance.tiff — `2b712fa4e0a0f594` · 56,708,546 B
- figure3_arbiter_behaviour.pdf — `692120d33ad3c4bb` · 38,167 B
- figure3_arbiter_behaviour.png — `14bb29cc8fa86c9a` · 161,622 B
- figure3_arbiter_behaviour.svg — `82cea16aa0dcc7c8` · 20,502 B
- figure3_arbiter_behaviour.tiff — `5fcf4cbb0354a6fc` · 22,206,914 B
- figure4_evaluation_design.pdf — `84c83261b21ae99d` · 41,728 B
- figure4_evaluation_design.png — `066666806874dfb5` · 215,689 B
- figure4_evaluation_design.svg — `e2457aebdfcf3245` · 25,734 B
- figure4_evaluation_design.tiff — `47e95c6c205b2e9f` · 39,374,918 B
- figure5_failure_modes.pdf — `1beb0185de78182e` · 31,905 B
- figure5_failure_modes.png — `67f19f5843917dff` · 120,054 B
- figure5_failure_modes.svg — `1c6601978469582d` · 17,543 B
- figure5_failure_modes.tiff — `347f4fae45e0b7bb` · 19,849,494 B

- source_data/figure1_architecture.csv — `a1099338c89af07f`
- source_data/figure2_accuracy_seeds.csv — `8458c27c3e235a59`
- source_data/figure2_confusion.csv — `258862bcaee34fb2`
- source_data/figure2_generalization_gap.csv — `f1dfc1ebaa5f639f`
- source_data/figure2_performance.csv — `32fb533a40aeaca9`
- source_data/figure2_subset_accuracy.csv — `8a6498729738238b`
- source_data/figure3_arbiter_transitions.csv — `99a9eb67b99f9dfb`
- source_data/figure3_changes_per_run.csv — `9c1a425ece2ed7fb`
- source_data/figure4_cases_per_layer.csv — `08408e3c5553e31b`
- source_data/figure4_grade_composition.csv — `ad549d9cc351648c`
- source_data/figure5_failure_modes.csv — `b59ef13d73fa0be8`

## 复现命令（自顶向下全链）

环境：Windows + Python 3.10.4（.venv）；所有命令前 `set PYTHONUTF8=1`。
LLM 依赖：主通道 = 智谱 GLM-5.3-flash（bigmodel coding 端点，.env 三行：DEEPSEEK_BASE_URL/DEEPSEEK_API_KEY/LLM_CHAT_MODEL）；
冻结评估（10,835 预测）产出时通道为 DeepSeek-v4.1-flash（Command Code 网关，已停用）——
规则层无 LLM（消融 rule_only≈full），通道更换不改变规则层判定，仅 ±1 级仲裁与解释层。

```bat
:: 0) 环境自检
.venv\Scripts\python.exe -m pytest tests/ -q

:: 1) 规则引文在线核验（Phase 3，已完成并冻结）
.venv\Scripts\python.exe scripts/verify_rule_citations.py

:: 2) 主评估（LLM 依赖；10,835 预测，~4h）
.venv\Scripts\python.exe scripts/run_phase5_eval.py --full --workers 4

:: 3) 统计推断（纯本地）
.venv\Scripts\python.exe scripts/stat_inference.py

:: 4) 消融（rule_only/rule_kg 本地；kg_only 经 LightRAG 查询）
.venv\Scripts\python.exe scripts/run_ablation.py --resume

:: 5) 扰动（LLM 依赖）
.venv\Scripts\python.exe scripts/run_perturbation_v2.py --fresh
.venv\Scripts\python.exe scripts/run_perturbation_noise.py --fresh

:: 6) 注释者一致性（LLM 依赖，GLM 跨厂商）
.venv\Scripts\python.exe scripts/run_llm_annotator_agreement.py --fresh

:: 7) 校准（dev 拟合 → intval 应用；产物含撤回标注）
.venv\Scripts\python.exe scripts/run_calibration.py

:: 8) 表格 + 图 + 组装（纯本地）
.venv\Scripts\python.exe scripts/generate_tables.py
.venv\Scripts\python.exe scripts/generate_figure_source_data.py
.venv\Scripts\python.exe scripts/figures_v2.py
.venv\Scripts\python.exe scripts/assemble_manuscript.py
.venv\Scripts\python.exe scripts/rebuild_figure2_data.py
.venv\Scripts\python.exe scripts/rebuild_tables_v24.py
.venv\Scripts\python.exe scripts/build_submission_pkg_local.py

:: 9) 三检（必须全绿）
.venv\Scripts\python.exe scripts/check_content_integrity.py
.venv\Scripts\python.exe "C:\Users\Administrator\.dsh\skills\medical-agent-writer\scripts\polish_bilingual.py" --project-root . --check-only
.venv\Scripts\python.exe -m pytest tests/ -q
```

断言基线（当前冻结值，重跑后必须复现）：
图 5/5 · 表 5/5 · [POOL- 残留 0 · 提交稿 0 ·
conformance 0.923 · 拒识 100% · 特异度 100% · 消融 rule_only 0.927 ·
扰动落差 0.000/危险 0 · 注释者 4/31（κ=0.02） · ECE raw 0.680 → 交叉验证 logistic 校准 0.082。

