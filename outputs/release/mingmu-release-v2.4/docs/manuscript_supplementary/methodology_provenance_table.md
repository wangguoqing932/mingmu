# 补充材料 S7. 方法学溯源表

> 评估证据与规则文件的绑定关系。快照文件字节精确（含换行符）。除标注 “LF blob” 者外，哈希均为检出（CRLF）形态 SHA-256 的前 8 位：`9ea0bd41` 与 `7d4e9406` 为 CRLF 检出值，`7db0ef18` 为同一评估文件的 LF blob 值。

| 评估证据 | 规则文件 | SHA-256 | git 提交 | 主要产物 |
|---|---|---|---|---|
| **2026-10-08/09 冻结基线运行的基线行（intval、阴性对照与拒绝层；表 5/6 基线值：`kg_only` 12.7%、`llm_only` 51.8%）**——在消融中该形态提供 intval 的 `kg_only`/`llm_only` 臂；其余场合仅为历史存档 | `configs/rules.yaml`（`8387652` 提交中的基线形态；15 规则/37 引文）；归档副本 `reviewer_package/rules/snapshot_rules_7d4e9406.yaml` | `7d4e9406`（CRLF 检出；LF blob `94daccfa…`） | `8387652` | `outputs/baseline_predictions.jsonl`（`lightrag` = `kg_only`，`pure_llm` = `llm_only`，`naive_rag` = 关键词 RAG；intval 1,165 + 阴性对照 930 + 拒绝层 575 = 每臂 2,670 条）——表 5/6 的基线行；LightRAG 索引按此快照构建且未重建 |
| **论文中由 LLM 评分的 full-system 结果与 inscope 基线臂（2026-10-22）**——四层 full-system（intval、negval、layer1、inscope）；inscope 的 `lightrag`/`naive_rag`/`pure_llm` 基线臂 | `configs/rules.yaml`（`62be456` 提交中的评估形态；16 规则/38 引文；LF blob 21,075 B / CRLF 检出 21,435 B）；归档副本 `reviewer_package/rules/configs_rules.yaml` | `9ea0bd41`（CRLF 检出；LF blob `7db0ef18`） | `62be456`（开发历史，见下方提交说明） | `outputs/baseline_predictions.jsonl` 的 `full_system` 行（2,825 条）、`outputs/inscope31_baselines.jsonl`（每基线方法 155 行）、`outputs/inscope31_full_multirun.jsonl`、`reviewer_package/predictions/inscope31_full_multirun_summary.json`（1,094 B，SHA-256 `05b24c2f…`），以及随包交付的评估记录：`reviewer_package/provenance/phase5_ablation.json`、`reviewer_package/provenance/phase5_calibration_v24.json`、`reviewer_package/provenance/phase5_stat_inference.json`（2,253 B，SHA-256 `703c26ef…`）、`reviewer_package/predictions/phase5_perturbation_v2.json` 与 `reviewer_package/predictions/phase5_perturbation_noise_variants.json`；发布归档的 `outputs/` 另含 `phase5_ablation.json`、`phase5_anchored_subset.json` 与 `phase5_calibration_v24.json` |
| 交付规则文件（作者引文格式化，16 规则/41 引文） | `configs/rules.yaml`（交付形态，2026-12-10；即公开快照中的 `configs/rules.yaml`）；归档副本 `outputs/release/mingmu-release-v2.4/configs/rules.yaml` 与 `reviewer_package/rules/rules_shipped.yaml` | `aea7e227`（CRLF） | 交付公开快照（2026-12-14） | 图 1 图注、摘要“41 条引文：30 条正式核验、11 条权威来源”声明、补充材料 S2（规则-证据映射），以及 2026-12-11 的 `rule_only`、`rule_kg`（rule+KG）与 `rule_llm`（rule+LLM）臂重放（`reviewer_package/predictions/ablation_predictions.jsonl`，3,960 行，SHA-256 `40259ffb…`；每臂 1,320 行：intval 1,165 + inscope 155；逐臂来源见 `outputs/phase5_ablation.json` 的 `config.provenance_by_arm`） |

**提交说明。** `8387652`（基线形态）与 `62be456`（评估形态）是本表引用的开发历史提交；其规则文件以字节精确形式保存在本仓库（`configs/snapshots/rules_7d4e9406.yaml`、`configs/snapshots/rules_evaluated_9ea0bd41.yaml`、`reviewer_package/rules/`），字节一致性由上方 SHA-256 值绑定。公开仓库快照（2026-12-14）以 `configs/rules.yaml` 携带交付的 41 引文形态（`aea7e227`），并携带归档的基线与评估快照；发布归档为同一树。

**运行批次。** 论文报告的数字来自三种规则形态：基线形态（`7d4e9406`）提供 2026-10-08/09 的基线行，包括表 4 中 intval 的 `kg_only`/`llm_only` 臂（12.7% 与 51.8%）；评估形态（`9ea0bd41`）提供 full-system 行与 inscope 基线臂（2026-10-22）；交付形态（`aea7e227`）提供图 1 图注、补充材料 S2 与 2026-12-11 重放，不改变 2026-10-22 的 full-system 预测。这一归属是运行批次，不是逐行的规则依赖：直接 LLM 与关键词 RAG 基线不读取 `rules.yaml`。逐臂来源记录在 `outputs/phase5_ablation.json` 的 `config.reuse` 与 `config.provenance_by_arm` 字段。

**§3.8 的 p 值**可由 `reviewer_package/provenance/phase5_stat_inference.json`（2,253 B，SHA-256 `703c26ef…`）复现：lightrag 16/0，原始 p = 3.05 × 10⁻⁵；pure_llm 23/0，原始 p = 2.38 × 10⁻⁷；naive_rag 28/0，原始 p = 7.45 × 10⁻⁹；Holm 校正后为 3.1 × 10⁻⁵、4.8 × 10⁻⁷ 与 2.2 × 10⁻⁸，与 §3.8 一致。

## 评估形态与交付形态的关系

交付形态与评估形态的差别只在引文与证据：绿茶规则新增两条人体研究引文（PMID 19629461，前瞻性西柚–他克莫司研究；PMID 42226872，绿茶–他克莫司病例报告），并补入姜黄的直接病例报告（Nayeri 2017，PMID 28104136），姜黄 rationale 的 PMID 由综述（28734960）更正为该病例。**规则的标志、严重度、患者因素与匹配逻辑逐字段相同**，在 31 项外部病例上的重放返回相同的触发规则与级别（31/31）。知识图谱索引早于姜黄规则、未重建；它只提供证据文本，不提供判级。


## 检索集成更正（2026-10-22）

一项溯源审计发现，更早的评估轮次没有接入 LightRAG 适配器，图证据从未进入仲裁上下文。更正后**四个层全部重跑**，§3 的全部 full-system 数字来自 2026-10-22 的四层重跑。表 4 中 intval 的 `kg_only`/`llm_only` 基线值（12.7% 与 51.8%）是 2026-10-08/09 的冻结基线行，原样沿用；确定性规则层在更正前后逐位一致。

## 评分预测背后的 LLM 端点

评分预测涉及三组产物，其中只有第一组的端点有文件可证：

- **`outputs/baseline_predictions.jsonl` 里的三个基线臂**（`pure_llm`、`naive_rag`、`lightrag`；各 2,670 行）是 2026-10-08/09 的冻结基线运行，产生于已停用的 DeepSeek-v4.1-flash 网关。
- **31 例系列在 `outputs/inscope31_baselines.jsonl` 里的基线臂**（每方法 155 行）是较晚的一次运行（2026-10-22）；文件未记录端点。
- **仲裁 / full-system 层**在已交付文件中没有端点记录，2026-12-11 的 `rule_llm` 行同样没有。因此本表不作单一端点声明。盲态注释者为 GLM-5.3-flash（智谱；论文 §2.7）；由于仲裁器端点未记录，不能假定注释者与仲裁器相互独立。

## 复现命令

下列命令是源码仓库命令；它们调用的 7 个脚本与 `outputs/phase5_metrics.json` 不在审稿人材料包或发布包内。报告的 2026-10-22 评估在提交 `62be456` 上计分。公开快照中的 `phase5_stat_inference.json` 是已被取代的文件；重新生成的文件为 `reviewer_package/provenance/phase5_stat_inference.json`（数值见上）。

```bash
# 报告评估（2026-10-22）；仲裁层的 LLM 端点未记录在预测文件中——见上节端点说明
python scripts/run_phase5_eval.py --full --methods full_system --allow-stale-index --workers 6 --out outputs/phase5_repro_predictions.jsonl
python scripts/run_inscope31_full_verify.py && python scripts/run_inscope31_full_multirun.py
python scripts/run_ablation.py --resume && python scripts/run_inscope31_baselines.py
python scripts/run_perturbation_v2.py --fresh && python scripts/run_perturbation_noise.py --fresh
```
