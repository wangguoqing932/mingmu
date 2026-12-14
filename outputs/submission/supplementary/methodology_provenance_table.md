# 补充材料 S7. 方法学溯源表

> 评估证据与规则文件的绑定关系。快照文件字节精确（含换行符）。除标注“LF blob”者外，哈希均为检出（CRLF）形态 SHA-256 的前 8 位。
> 注意：git 以 LF 存储这些 YAML、以 CRLF 检出，因此同一份字节在 blob 与工作区中哈希不同。本表 `9ea0bd41` 与 `7d4e9406` 为 CRLF 检出形态的 SHA-256，`7db0ef18` 为同一评估文件的 LF blob SHA-256。

| 评估证据 | 规则文件 | SHA-256 | git 提交 | 主要产物 |
|---|---|---|---|---|
| **2026-10-08/09 冻结基线运行的基线行（intval、阴性对照与拒绝层；表 5/6 基线值：`kg_only` 12.7%、`llm_only` 51.8%）**——在消融中该形态提供 intval 的 `kg_only`/`llm_only` 臂；其余场合仅为历史存档 | `configs/rules.yaml`（`8387652` 提交中的基线形态；15 规则/37 引文）；归档副本 `reviewer_package/rules/snapshot_rules_7d4e9406.yaml` | `7d4e9406`（CRLF 检出；LF blob `94daccfa…`） | `8387652` | `outputs/baseline_predictions.jsonl`（`lightrag` = `kg_only`，`pure_llm` = `llm_only`，`naive_rag` = 关键词 RAG；intval 1,165 + 阴性对照 930 + 拒绝层 575 = 每臂 2,670 条）——表 5/6 的基线行；LightRAG 索引按此快照构建且未重建 |
| **论文中由 LLM 评分的 full-system 结果与 inscope 基线臂（2026-10-22）**——四层 full-system（intval、negval、layer1、inscope）；inscope 的 `lightrag`/`naive_rag`/`pure_llm` 基线臂 | `configs/rules.yaml`（`62be456` 提交中的评估形态；16 规则/38 引文；LF blob 21,075 B / CRLF 检出 21,435 B）；归档副本 `reviewer_package/rules/configs_rules.yaml` | `9ea0bd41`（CRLF 检出；LF blob `7db0ef18`） | `62be456`（开发历史，见下方提交说明） | `outputs/baseline_predictions.jsonl` 的 `full_system` 行（2,825 条）、`outputs/inscope31_baselines.jsonl`（每基线方法 155 行）、`outputs/inscope31_full_multirun.jsonl`、`reviewer_package/predictions/inscope31_full_multirun_summary.json`（1,094 B，SHA-256 `05b24c2f…`），以及随包交付的评估记录：`reviewer_package/provenance/phase5_ablation.json`、`reviewer_package/provenance/phase5_calibration_v24.json`、`reviewer_package/provenance/phase5_stat_inference.json`（2,253 B，SHA-256 `703c26ef…`）、`reviewer_package/predictions/phase5_perturbation_v2.json` 与 `reviewer_package/predictions/phase5_perturbation_noise_variants.json`；发布归档的 `outputs/` 另含 `phase5_ablation.json`、`phase5_anchored_subset.json` 与 `phase5_calibration_v24.json` |
| 交付规则文件（作者引文格式化，16 规则/41 引文） | `configs/rules.yaml`（交付工作树形态，2026-12-10；从未提交）；归档副本 `outputs/release/mingmu-release-v2.4/configs/rules.yaml` 与 `reviewer_package/rules/rules_shipped.yaml` | `aea7e227`（CRLF） | 工作树，2026-12-10（从未提交） | 图 1 图注、摘要“41 条引文：30 条正式核验、11 条权威来源”声明、补充材料 S2（规则-证据映射），以及 2026-12-11 的 `rule_only`、`rule_kg`（rule+KG）与 `rule_llm`（rule+LLM）臂重放（`reviewer_package/predictions/ablation_predictions.jsonl`，3,960 行，SHA-256 `40259ffb…`；每臂 1,320 行：intval 1,165 + inscope 155；逐臂来源见 `outputs/phase5_ablation.json` 的 `config.provenance_by_arm`） |

**提交说明。** `8387652`（基线形态）与 `62be456`（评估形态）是开发历史提交；二者都不是公开的 2 提交 orphan 快照 `d5579a2` 的祖先。两提交中的规则文件均为 `configs/rules.yaml`；归档副本随包提供。`d5579a2:configs/rules.yaml` **即**评估字节（LF blob `7db0ef18…`；CRLF 检出 `9ea0bd41…`，21,435 B），与 `reviewer_package/rules/configs_rules.yaml` 逐字节相同；因此该快照确实含评估形态，包内为归档副本。该快照另含 `configs/snapshots/rules_353431ee.yaml` 与 `configs/snapshots/rules_7d4e9406.yaml`。基线字节以 `reviewer_package/rules/snapshot_rules_7d4e9406.yaml` 交付（CRLF，`7d4e9406…`）。交付的 41 引文形态（`aea7e227…`）从未提交：它存在于未提交的工作树，并作为交付副本存在于 `outputs/release/mingmu-release-v2.4/configs/rules.yaml` 与 `reviewer_package/rules/rules_shipped.yaml`。这些归档路径由 `949567b`/`8abd5d2` 引入，但那两个提交中仍是评估字节 `9ea0bd41`；交付副本的 `aea7e227` 字节来自未提交的工作树。

**本表列出产生论文报告数字的全部三种规则形态：基线形态（`7d4e9406`，15 规则/37 引文；2026-10-08/09 的 intval、阴性对照与拒绝层基线行，每基线方法 2,670 行，并在消融中提供 intval 的 `kg_only`/`llm_only` 臂）、评估形态（`9ea0bd41`，16 规则/38 引文；full-system 行与 inscope 基线臂，2026-10-22）与交付形态（`aea7e227`，16 规则/41 引文；2026-12-11 重放与图 1 图注）。** 三种形态并非同一规则版本：2026-10-08/09 的基线行（含 intval 的 `kg_only`/`llm_only` 臂）早于姜黄规则，由 `7d4e9406` 产生，即混入表 5 的第三种规则形态；表 5/6 中其 intval 数值 12.7%（`kg_only`）与 51.8%（`llm_only`）出自该形态。这一归属是运行年代（run vintage），不是逐行规则依赖：direct-LLM 与关键词 RAG 基线不读取 `rules.yaml`。full-system 行与 inscope 基线臂于 2026-10-22 按评估形态 `9ea0bd41` 评分；交付形态提供图 1 图注、摘要的“41 条引文：30 条正式核验、11 条权威来源”声明、补充材料 S2 与 2026-12-11 重放；它不改变 2026-10-22 的 full-system 预测。2026-12-11 重放是交付形态自身的评分产物，不是对 2026-10-22 各行的重新评分。表 5 的逐臂来源（含早期基线臂与 2026-12-11 重放）记录在 `outputs/phase5_ablation.json` 的 `config.reuse` 与 `config.provenance_by_arm` 字段及回复信 R2-6；本表记录各形态的规则文件绑定，不重复臂级细节。

**§3.8 的 p 值可由 `reviewer_package/provenance/phase5_stat_inference.json`（2,253 B，SHA-256 `703c26ef…`；2026-12-11 重生成）复现。** 该文件现以 `inscope31_baselines.jsonl` 的 31 例基线臂与 full system 配对（旧版仅由 `baseline_predictions.jsonl` 生成，而该文件中没有这一序列的基线臂），其 inscope 行为：lightrag 16/0，原始 p = 3.05 × 10⁻⁵；pure_llm 23/0，原始 p = 2.38 × 10⁻⁷；naive_rag 28/0，原始 p = 7.45 × 10⁻⁹；Holm 校正后 3.1 × 10⁻⁵、4.8 × 10⁻⁷、2.2 × 10⁻⁸，与 §3.8 一致。上述数值已于 2026-12-11 由两个预测文件独立复算（病例级 ≥ 3/5 完全判对、精确 McNemar、三基线 Holm），与存储值逐位相同。

## 评估形态与交付形态的关系

交付形态与评估形态的差异在引文、证据与一处姜黄 rationale 更正（三条引文：绿茶 2→4，姜黄 1→2）：绿茶规则新增两条人体研究引文（PMID 19629461，西柚–他克莫司前瞻性研究；PMID 42226872，绿茶–他克莫司病例报告）；姜黄规则补入直接病例报告（Nayeri 2017，PMID 28104136），并把 rationale 中的 PMID 从综述（28734960）更正为病例。**规则旗标、严重度、患者因素与匹配逻辑逐字段相同**，31 例外部病例重放的触发规则与级别完全一致（31/31）。评估形态仍为 `9ea0bd41`。

知识图谱索引早于姜黄规则，未重建。陈旧性已在论文局限中披露；图检索只提供证据文本，不提供判级。

## 检索集成更正（2026-10-22）

项目对照论文的溯源审计（`docs/PROJECT_VS_PAPER_AUDIT.md`）发现：在更早的评估轮次中，被评估流水线里的 LightRAG 适配器从未接入（`SafetyAgent(lightrag=None)`），图证据从未到达仲裁上下文。更正（配额合并、`query_context` 快速通道、查询级落盘缓存 `data/processed/kg_query_cache.jsonl`）之后，**全部四层完整重跑**，论文 §3 中的所有 full-system 数字出自 2026-10-22 的四层重跑（full-system 预测行记录系统标识与 `kg_evidence_count`）。表 5/6 中 intval 的 `kg_only`/`llm_only` 基线值（12.7%/51.8%）并非出自该次重跑：它们是上表第一行记录的 2026-10-08/09 冻结基线行，原样复用。确定性规则层（rule_only/rule_kg）的判级与更正前逐位一致（表 5），说明更正只影响图证据集成路径。

## 评分预测背后的 LLM 端点

评分预测涉及三组产物，其中只有第一组的端点有文件可证：

- **`outputs/baseline_predictions.jsonl` 里的三个基线臂**（`pure_llm`、`naive_rag`、`lightrag`，每臂 2,670 行：intval 1,165 + 阴性对照 930 + 拒绝层 575）是 2026-10-08/09 渠道切换之前产出的冻结基线运行，跑在已停用的 DeepSeek-v4.1-flash（Command Code 网关）上。这些行与一份 2026-10-08 17:22 的基线预测备份对应行逐字段相同（latency 亦相同）；该备份每臂另多出 40 行（8 个 inscope 病例 × 5 seed），其中 7 例属于 31 例系列、其基线行现放在 `inscope31_baselines.jsonl`，第 8 例 `inscope_11675844` 不在当前系列。这些行早于渠道切换，`docs/COMMITMENTS_LEDGER.md` 记载 2026-10-09 才切到 GLM。
- **31 例系列在 `outputs/inscope31_baselines.jsonl` 里的基线臂**（每方法 155 行，mtime 2026-10-22 09:08）不是该早期基线运行的行：两处共有的 7 个病例中，105 条重叠行有 31 条判级不同，且没有任何一行的 latency 与备份相同（70 条在两文件中都有 latency 且全部不同；当前文件里的 35 条 naive_rag 行没有 latency）。这是一次更晚的运行，文件未记录其端点。
- **仲裁 / full-system 层**在产物中同样没有端点记录：预测行与源仓库的 `outputs/phase5_metrics.json`（未随包）都没有 model 字段，2026-12-11 的 `rule_llm` 行（`reviewer_package/predictions/ablation_predictions.jsonl`）同样没有 model 或 endpoint 字段。2026-10-22 的 full-system 运行由哪个端点服务，**无法从随包文件确认**，须待网关账单核实。在核实之前，本表不作单一端点声明；早期草稿中“单一 LLM 端点”的措辞应删除，不要换成一个未经核实的值。盲态注释者在 §2.7 记为 GLM-5.3-flash（智谱）；由于仲裁器端点未记录，注释者与仲裁器的模型独立性不能假定为成立或不成立。

## 复现命令

下列命令是源码仓库命令，不是随包命令。它们调用的 7 个脚本（`run_phase5_eval.py`、`run_inscope31_full_verify.py`、`run_inscope31_full_multirun.py`、`run_ablation.py`、`run_inscope31_baselines.py`、`run_perturbation_v2.py`、`run_perturbation_noise.py`）与 `outputs/phase5_metrics.json` **不**包含在审稿人包或发布归档中：归档的 `scripts/` 只有清单校验器、审计、规范数字推导与演示脚本。报告的 2026-10-22 评估在提交 `62be456` 上计分；第一条命令中的 `--out` 保护只存在于交付的未提交工作树。公开快照 `d5579a2` 是旧树：其 `scripts/` 早于该保护，其同路径 `outputs/phase5_stat_inference.json`（1,975 B，SHA-256 `e39345b2…`）是被取代的版本，inscope 行仍为三基线各 30/0、原始 p = 0.0。此处交付的重生成文件是 `reviewer_package/provenance/phase5_stat_inference.json`（2,253 B，SHA-256 `703c26ef…`）；其数值见上方 §3.8 段。

```bash
# 报告评估（2026-10-22）；仲裁层的 LLM 端点未记录在预测文件中——见上节端点说明
python scripts/run_phase5_eval.py --full --methods full_system --allow-stale-index --workers 6 --out outputs/phase5_repro_predictions.jsonl
python scripts/run_inscope31_full_verify.py && python scripts/run_inscope31_full_multirun.py
python scripts/run_ablation.py --resume && python scripts/run_inscope31_baselines.py
python scripts/run_perturbation_v2.py --fresh && python scripts/run_perturbation_noise.py --fresh
```
