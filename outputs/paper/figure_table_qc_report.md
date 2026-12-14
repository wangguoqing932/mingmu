# Figure & Table QC Report (writer phase 7_1, v3.0)

- Date: 2026-10-22
- Overall: PASS ✅

| Check | Result | Detail |
|---|---|---|
| F1 | ✅ | 5 figure contracts found (expected ≥5) |
| F3 | ✅ | figure1: 1 panels parsed |
| F2 | ✅ | figure1 source_data outputs/figures/source_data/figure1_architecture.csv OK |
| F4 | ✅ | figure1: 2 rendered file(s) |
| F3 | ✅ | figure2: 4 panels parsed |
| F5 | ✅ | figure2 source_data carries dataset_id + dataset_role |
| F2 | ✅ | figure2 source_data outputs/figures/source_data/figure2_performance.csv OK |
| F4 | ✅ | figure2: 2 rendered file(s) |
| F3 | ✅ | figure3: 2 panels parsed |
| F2 | ✅ | figure3 source_data outputs/figures/source_data/figure3_arbiter_transitions.csv OK |
| F4 | ✅ | figure3: 2 rendered file(s) |
| F3 | ✅ | figure4: 2 panels parsed |
| F2 | ✅ | figure4 source_data outputs/figures/source_data/figure4_cases_per_layer.csv OK |
| F4 | ✅ | figure4: 2 rendered file(s) |
| F3 | ✅ | figure5: 1 panels parsed |
| F2 | ✅ | figure5 source_data outputs/figures/source_data/figure5_failure_modes.csv OK |
| F4 | ✅ | figure5: 2 rendered file(s) |
| T1 | ✅ | registry_summary.csv OK |
| T1 | ✅ | rule_list.csv OK |
| T1 | ✅ | performance_matrix.csv OK |
| T1 | ✅ | validation_distribution.csv OK |
| T1 | ✅ | dataset_summary.csv OK |
| T1 | ✅ | performance_by_dataset.csv OK |
| T2 | ✅ | 8 numbered body tables (6 publication markdown files in outputs/tables + 2 inline: Table 4, Table 8) |
| T3 | ✅ | dev-guideline-label: declared n_cases=321 vs cases.jsonl=321 |
| T3 | ✅ | intval-exam-bank: declared n_cases=233 vs cases.jsonl=233 |
| T3 | ✅ | extval-literature-cases: declared n_cases=115 vs cases.jsonl=115 |
| T4 | ✅ | all proportion metrics within [0,1] |
| T4 | ✅ | no gap rows required (single validation dataset) |

---

**Author action required.** Review the figures and tables yourself.
If correct: `author_gate.py confirm --phase 7_1`.
If not: `author_gate.py reject --phase 7_1 --note "<what to fix>"`.
