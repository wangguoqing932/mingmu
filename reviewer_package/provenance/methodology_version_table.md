# 补充材料 S7. 方法学版本表（Methodology Version Table）

> 评估证据与规则快照的绑定关系。快照文件字节精确（含换行符），哈希为 SHA-256 前 8 位。
> 注意：git blob 以 LF 存储、工作区检出为 CRLF——哈希必须对**检出形态**计算
> （`git show <commit>:configs/rules.yaml | unix2dos | sha256sum`）。

| 评估证据 | 规则快照 | SHA-256 | git 提交 | 主要产物 |
|---|---|---|---|---|
| ~~intval/negval/layer1 v2.2 冻结五 seeds（v2.1–v2.3 历史）~~ | `configs/snapshots/rules_7d4e9406.yaml` | `7d4e9406` | `8387652` | 已被 v2.4 全量重跑取代；仅作历史归档 |
| ~~inscope-31 v2.3 重评（修复前轮次）~~ | `configs/snapshots/rules_353431ee.yaml` | `353431ee` | `f238491` | 已被 v2.4 全量重跑取代；仅作历史归档 |
| 交付规则文件（作者引文格式化，16 规则/38 引文） | `configs/rules.yaml` | `9ea0bd41` | `62be456` | 图 1 图注、摘要"38 verified citations"、附录 A |
| **论文全部评分结果（v2.4 全量重跑，2026-10-22）** | `configs/rules.yaml` | `9ea0bd41` | `62be456` | `outputs/baseline_predictions.jsonl`（10,835 行）、`inscope31_full_multirun.{jsonl,_summary.json}`、`inscope31_baselines.{jsonl,_metrics.json}`、`ablation_predictions.jsonl`、`phase5_{metrics,ablation,stat_inference,calibration_v24,perturbation_v2,perturbation_noise_variants}.json` |

## 快照间语义关系

- `7d4e9406 → 353431ee`：+1 规则（turmeric_cyp3a4_immunosuppressant）+ 姜黄旗标扩展。
  即 §3.8 所述目录覆盖缺口的修复本体。
- `353431ee → 9ea0bd41`：仅引文元数据变化（文献引文改写为作者-年份格式；sjw 规则第二条引文
  PMID:28885074 在 `353431ee` 中已存在，本次未增删任何引文）。**规则旗标/严重度/患者因素/rule 体逐字段相同**
  （`scripts/verify_rule_snapshots.py` 核验），判级行为等价。
- 知识图谱索引建于 `7d4e9406`，v2.4 重跑未重建索引（陈旧性已在论文 Limitations 披露；
  图检索供给证据文本而非判级）。

## v2.4 检索集成修复（2026-10-22）

项目对照论文的溯源审计（`docs/PROJECT_VS_PAPER_AUDIT.md`）发现：v2.1–v2.3 各轮的
被评估流水线中 LightRAG 适配器从未接入（`SafetyAgent(lightrag=None)`），图证据从未
到达仲裁上下文。修复（配额合并 + `query_context` 快速通道 + 查询级落盘缓存
`data/processed/kg_query_cache.jsonl`）之后，**全部四层完整重跑**，论文 §3 全部数字
出自重跑产物（系统版本 `mingmu-screening v2.4`，见各预测行的 `system_version`
与 `kg_evidence_count` 字段）。确定性规则层（rule_only/rule_kg）判级与修复前逐位
一致（表 6），证明修复只影响图证据集成路径。

## 复现命令

```bash
# 验证快照哈希
sha256sum configs/snapshots/rules_353431ee.yaml   # 353431ee…
# 从 git 历史再提取（CRLF 形态，与评估时工作区字节一致）
git show f238491:configs/rules.yaml | unix2dos > configs/snapshots/rules_353431ee.yaml
# v2.4 重跑（GOAT/GLM 端点）
python scripts/run_phase5_eval.py --full --methods full_system --allow-stale-index --workers 6
python scripts/run_inscope31_full_verify.py && python scripts/run_inscope31_full_multirun.py
python scripts/run_ablation.py && python scripts/run_inscope31_baselines.py
python scripts/run_perturbation_v2.py --fresh && python scripts/run_perturbation_noise.py --fresh
python scripts/run_calibration_v24.py
```
