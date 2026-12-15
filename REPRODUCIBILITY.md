# 明目研究包 · 清单与复现指南（REPRODUCIBILITY）

生成：2026-12-15 ｜ 哈希与大小：各条于 2026-12-15 按当前交付树逐条重算（此前“2026-12-11 复核”的标注不成立，当时 10 条与交付字节不符） ｜ 评估态规则 SHA 9ea0bd41e94bfe49…（`reviewer_package/rules/configs_rules.yaml`，产出 2026-10-22 结果） ｜ 交付态规则 SHA aea7e227bc0e57e4…（`configs/rules.yaml` / `reviewer_package/rules/rules_shipped.yaml`，16 规则 / 41 引文；索引按 v2.2 快照 7d4e9406 构建） ｜ 评估通道：2026-10-22 报告的仲裁/完整系统运行未在冻结文件中记录端点（注释者为 GLM-5.3-flash）；仅 v2.2 基线账本记录 DeepSeek-v4.1-flash（冻结）

## 包结构（SHA256 前 16 位）

> 下表哈希与大小是 2026-12-15 交付树的实测值，随任何产物重生成而变；重跑生成脚本后须整体重算，不得沿用旧值。

### 手稿 Manuscript

- **outputs/paper/manuscript.en.md** — `74eb0f1a4650c077` · 66,461 B · 英文主稿（投稿/发布用，41 条编号引用）
- **outputs/paper/manuscript.md** — `2c63f8ebe8a7ced5` · 61,810 B · 中文全文（逐节镜像，作者审阅版）
- **outputs/paper/figure_legends.md** — `96b74225b3dfe0f5` · 3,273 B · 图注（双语，图 1–6）
- **outputs/paper/outline.md** — `9aae623e6517c80b` · 5,852 B · T7.1 大纲（历史存档）
- **outputs/paper/citation_pool.json** — `7f9273ba075185c7` · 61,002 B · 引用池（82 条候选；三源核验、撤回标记与检索式记录）
- **outputs/paper/citation_order.json** — `7d28cc2b2620577d` · 1,073 B · 引用编号映射（正文 [n] ↔ 池条目）
- **outputs/paper/figure_table_qc_report.md** — `27e3fa1b35968ae0` · 2,075 B · 图件表格 QC 报告（7_1 提交物）

### 图表 Figures & Tables


### 冻结结果 Frozen Results（全部结论的唯一数字来源）

- **outputs/phase5_metrics.json** — `4a51310facf09573` · 13,206 B · 主评估：10,835 预测逐方法×数据集×种子指标
- **outputs/phase5_stat_inference.json** — `703c26ef3ed04c32` · 2,253 B · 统计推断：McNemar/Holm/bootstrap CI + 设计符合性验收
- **outputs/phase5_ablation.json** — `7b030ee669a3c5b4` · 7,826 B · 六配置消融（rule_only/rule_kg/rule_llm/kg_only/llm_only/full；rule+KG 1,320 行 n_kg_evidence=2）
- **outputs/phase5_perturbation_v2.json** — `9b97c75558a60f0e` · 633 B · 扰动双臂（5 个模板复述 0.897–0.931，原 0.914，最大落差 0.017；字符噪声 58/58 拒识、危险 0）
- **outputs/writer/llm_annotator_agreement.json** — `803861b86a1f33ac` · 5,652 B · 跨厂商注释者一致性（31 项：4/31 精确、κ=0.02、24/31 UNKNOWN；拒识层内容效度 55/61=90.2%）
- **outputs/phase5_anchored_subset.json** — `ffff471cd853a095` · 784 B · 锚定子集敏感性（128 锚定 case 级 0.773 vs 纯设计 1.000）
- **outputs/phase5_calibration.json** — `aafcf440b8d6831c` · 970 B · 校准（含 acceptance_retracted=true 撤回标注）
- **outputs/phase5_provenance.json** — `1148bac7168e13c1` · 1,367 B · 全包溯源（逐产物 SHA + 备份链 + 幂等证明）
- **outputs/phase5_f4_decision.json** — `fe7a0be74ddf1d1b` · 1,098 B · 专家路线判定快照（Branch B 终态）
- **outputs/crosscut_analysis.json** — `bc219cbef00de6d8` · 1,068 B · 横切：ECE/亚组/报警负担/FN-FP 计数
- **outputs/phase5_machine_verification.json** — `53b2ceee5380316c` · 17,589 B · 机器验证（引文完整性/蕴含率）
- **outputs/citation_verification_report.json** — `dfe522342818cc10` · 76,154 B · Phase 3 规则引文在线核验（16 规则、41 条引文：30 条正式核验 + 11 条权威来源）
- **outputs/perturbation_noise_predictions.jsonl** — `eb1e6399748da3e9` · 19,356 B · 噪声变体逐条预测
- **outputs/ablation_predictions.jsonl** — `40259ffb2a0813ae` · 1,308,746 B · 消融逐条预测（3,960 行；rule_kg 每行含 n_kg_evidence=2）
- **outputs/baseline_predictions.jsonl** — `c7e9ff4b462fe07a` · 8,882,236 B · 主评估逐条预测（10,835 行全布局）
- **outputs/tables/** — 目录：表 1–5 的 markdown（文件名沿用历史词干：table3、table6、table7）+ 9 个 CSV + 1 个 JSON（15 个文件；table1_registry.md、table2_rules.md 与 rule_list.csv 亦随 reviewer package 交付）

### 补充材料 Supplementary

- **docs/manuscript_supplementary/search_protocol.md** — `c49b1792080ecbec` · 1,313 B · 原始检索方案（三族检索式 + 命中数 + 最近竞品甄别）
- **docs/manuscript_supplementary/future_expert_protocol.md** — `193906f47069a003` · 1,996 B · 专家验证协议（证据-结论一致性审查，投稿后可执行）
- **docs/manuscript_supplementary/journal_recommendation.md** — `cd9e3d12f67032e1` · 3,107 B · 期刊推荐分析（JAMIA 首推+梯队）
- **docs/manuscript_supplementary/reference_grading_dossier.md** — `880677bd9dd978f7` · 21,060 B · 补充材料 S11：七例文献病例证据档案、判级决策规则、外部锚点表与规则化复评协议
- **outputs/reference_grading_dossier.json** — `80edc1535bc4c177` · 10,421 B · 七例档案的结构化记录（结局域、归因、严重度、确定性、锚点状态与一致性）
- **docs/manuscript_supplementary/../audits//** — 八轮审计归档（AUDIT_FIX 系列）（5 个文件）
- **docs/COMMITMENTS_LEDGER.md** — `4bc8026b63d0114a` · 9,549 B · 承诺台账（C1–C10 逐条状态）
- **docs/DEV_RUNBOOK.md** — `2009093db27f26c0` · 2,308 B · 环境与运行纪律（PYTHONUTF8/冻土/真跑纪律）
- **docs/data_sources.md** — `a8a730dd5feb5a42` · 1,170 B · 数据源清单（五数据集×来源×金标准×n）

### 逐条审稿 Multi-perspective Review

- **outputs/paper/审稿报告_多方位合议_20261009.md** — `30fe0e644345f582` · 4,468 B · 四审稿人合议报告（NEJM/JAMA/BMJ×NM/Lancet 全文）

### 图件明细（6 套图 × 4 格式 + 源数据；构建 stem ≠ 显示序）

> 大小与 SHA256 前 16 位为 2026-12-15 对本交付树 `outputs/figures/` 的实测值；任何重渲染后须整体重算，不得沿用。
> 构建 stem 按内容命名，正文显示序按首次引用编号；映射与复制/重命名逻辑见
> `outputs/paper/figure_legends.md` 末尾的 Figure files 说明 与 `scripts/build_submission_pkg_local.py:125-132`。

| 显示序 | 构建 stem（`outputs/figures/`） |
|---|---|
| 图 1 | `figure1_architecture` |
| 图 2 | `figure6_worked_example` |
| 图 3 | `figure4_evaluation_design` |
| 图 4 | `figure3_arbiter_behaviour` |
| 图 5 | `figure2_performance` |
| 图 6 | `figure5_failure_modes` |

- figure1_architecture.pdf — `7fb777a0a8fd877f` · 61,500 B
- figure1_architecture.png — `38ab90f446557807` · 200,282 B
- figure1_architecture.svg — `f915bc42ce95b80d` · 12,158 B
- figure1_architecture.tiff — `10704a82586e6a47` · 461,760 B
- figure2_performance.pdf — `2a8db59cd3c9af5d` · 67,363 B
- figure2_performance.png — `a4141638be0ce174` · 465,822 B
- figure2_performance.svg — `d60a0e304ed2ec6d` · 74,743 B
- figure2_performance.tiff — `4243d3c9fc565c29` · 816,834 B
- figure3_arbiter_behaviour.pdf — `1e0d3699af66bb76` · 38,209 B
- figure3_arbiter_behaviour.png — `35579ef988ccb656` · 161,182 B
- figure3_arbiter_behaviour.svg — `50dcf98a3be00a2f` · 20,741 B
- figure3_arbiter_behaviour.tiff — `375920997b7e673d` · 382,636 B
- figure4_evaluation_design.pdf — `2920481a1e038984` · 41,728 B
- figure4_evaluation_design.png — `066666806874dfb5` · 215,689 B
- figure4_evaluation_design.svg — `95db422614a802c2` · 25,734 B
- figure4_evaluation_design.tiff — `1c6425e21abb2e4e` · 496,016 B
- figure5_failure_modes.pdf — `26f17be8000f53cb` · 31,905 B
- figure5_failure_modes.png — `67f19f5843917dff` · 120,054 B
- figure5_failure_modes.svg — `e86c6c515056a8ad` · 17,543 B
- figure5_failure_modes.tiff — `835539c8ded693fe` · 297,774 B
- figure6_worked_example.pdf — `c528e9f42f16b193` · 933,538 B
- figure6_worked_example.png — `adc439b2eb96668b` · 1,021,945 B
- figure6_worked_example.svg — `f612bb923d4f9985` · 1,140,023 B
- figure6_worked_example.tiff — `f5cc34e95bfea40f` · 1,534,762 B

- source_data/figure1_architecture.csv — `a1099338c89af07f`
- source_data/figure2_accuracy_seeds.csv — `8458c27c3e235a59`
- source_data/figure2_accuracy_seeds_split.csv — `a0b8b0c02ffe495d`
- source_data/figure2_confusion.csv — `873fbfbbb93b4afa`
- source_data/figure2_performance.csv — `32fb533a40aeaca9`
- source_data/figure2_subset_accuracy.csv — `8a6498729738238b`
- source_data/figure3_arbiter_transitions.csv — `99a9eb67b99f9dfb`
- source_data/figure3_changes_per_run.csv — `9c1a425ece2ed7fb`
- source_data/figure4_cases_per_layer.csv — `59e8f70e92f117bc`
- source_data/figure4_grade_composition.csv — `ad549d9cc351648c`
- source_data/figure5_failure_modes.csv — `b59ef13d73fa0be8`
- source_data/figure5_failure_modes_split.csv — `5e71aad9c8b39da1`

## 复现命令（自顶向下全链）

环境：Windows + Python 3.10.4（.venv）；所有命令前 `set PYTHONUTF8=1`。
LLM 依赖：主通道 = 智谱 GLM-5.3-flash（bigmodel coding 端点，.env 三行：DEEPSEEK_BASE_URL/DEEPSEEK_API_KEY/LLM_CHAT_MODEL）；
三条基线臂（2026-10-08/09 的 graph-RAG、keyword-RAG、direct-LLM 账本）产出时通道为
DeepSeek-v4.1-flash（Command Code 网关，已停用）；仲裁器与完整系统端点未记录在冻结文件中，
因此不对单一端点作声明（manuscript §2.9）。
规则层无 LLM（消融 rule_only≈full），通道更换不改变规则层判定，仅 ±1 级仲裁与解释层。

```bat
:: 0) 环境自检
.venv\Scripts\python.exe -m pytest tests/ -q

:: 1) 规则引文核验（Phase 3 已冻结）：脚本不随包交付，直接使用冻结产物
::    outputs/citation_verification_report.json（76,154 B，SHA-256 dfe522342818cc10…；rules_yaml_sha256=aea7e227…；16 规则 / 41 引文）

:: 2) 主评估（LLM 依赖；10,835 预测，~4h）；--out 必填，否则脚本拒绝截断冻结的 baseline_predictions.jsonl
.venv\Scripts\python.exe scripts/run_phase5_eval.py --full --workers 4 --out outputs/phase5_repro_predictions.jsonl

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

:: 9) 三检（必须全绿；polish_bilingual 为仓库外写作检查，不随包交付，此处不再调用）
.venv\Scripts\python.exe scripts/check_content_integrity.py
.venv\Scripts\python.exe -m pytest tests/ -q
```

断言基线（2026-10-22 评估 vintage 的冻结记录；数值以所列 record 文件为准，不承诺当前实现重跑逐位复现）：
图 6/6 · 表 5/5 · [POOL- 残留 0 · 提交稿 0 ·
conformance 0.862（record-level，phase5_metrics.json）/ 0.876（case-level，phase5_stat_inference.json） · 拒识 100% · 特异度 100% · 消融 rule_only 0.927 ·
扰动最大落差 0.017（原 0.914，5 模板 0.897–0.931）/危险 0 · 注释者 4/31（κ=0.02） · ECE raw 0.680 → 交叉验证 logistic 校准 0.082。

注：旧表所写 conformance 0.923 是已作废的 v2.2 历史值，不是当前冻结值；当前 full_system 的 intval accuracy 为 0.862（record）/ 0.876（case-level）。

