# Figure & Table QC Report (Writer 7_1)

生成: outputs/writer/fig_table_qc.md | A1 定性已生效（intval=consistency test）| F4=Branch B

## Figures（16/20 实文件 + figure3 显式挂账）
- ✅ figure1_architecture: pdf, png, svg, tiff
- ✅ figure2_performance: pdf, png, svg, tiff
- ✅ figure3_demo_case: pdf, png, svg, tiff
- ✅ figure4_reasoning_trace: pdf, png, svg, tiff
- ⏳ figure3_expert_agreement: 0/4（C4 专家数据未回填，状态标记 README_figure3_status.md 在位；回传后一键出图）

## Source Data
- figure1_architecture.csv: 5 data rows
- figure2_generalization_gap.csv: 3 data rows
- figure2_performance.csv: 40 data rows
- figure3_expert_agreement.csv: 0 data rows
- figure3_demo_case.csv: 5 data rows
- figure4_reasoning_trace.csv: 3 data rows

## Tables（outputs/tables/）
- ablation_matrix.csv: 10 rows
- dataset_summary.csv: 5 rows
- fn_root_cause.csv: 14 rows
- performance_by_dataset.csv: 6 rows
- performance_matrix.csv: 80 rows
- registry_summary.csv: 2 rows
- rule_list.csv: 15 rows
- validation_distribution.csv: 10 rows

## QC 断言（check_content_integrity 11/11 PASS + 本报告补充核验）
- ECE 论文口径唯一：0.521（intval record-level）；0.502 已改名 reference_only
- 全仓 claim 面 A1 措辞验收清洁（C8）
- layer1 无 gold_risk_level（C5）；meta n 值与实际行数一致（C7）
- 校准撤回标注在位（C4/C4b）；扰动 v2 结论布尔明确（C6）
- graphml 权威计数 1867/2342（2918/2678 旧数已全仓清理）

## 遗留（显式，不阻塞 7_1 提交）
- figure3 待 C4 专家回传（Branch B 期间以状态标记呈现）
- figure2 panel_b/c 为 Writer 精修占位（D7 已注数据来源）
