# Table 4. Performance by configuration and evaluation layer (record level, five runs)

| Configuration | Accuracy | Sensitivity (HIGH) | Under-warning | Accuracy | Sensitivity (HIGH) | Under-warning | Specificity | Unknown rate |
|---|---|---|---|---|---|---|---|---|
| Rule only (deterministic) | 0.927 | 0.887 | 0.047 | 0.935 | 0.867 | 0.065 | — | — |
| Rule + KG, no arbiter | 0.927 | 0.887 | 0.047 | 0.935 | 0.867 | 0.065 | — | — |
| Rule + LLM, no KG | 0.904 | 0.853 | 0.057 | 0.858 | 0.827 | 0.142 | — | — |
| Full system (Mingmu) | 0.862 | 0.811 | 0.071 | 0.884 | 0.907 | 0.116 | 1.000 | 1.000 |
| Graph-retrieval RAG | 0.127 | 0.377 | 0.833 | 0.432 | 0.840 | 0.568 | 0.995 | 0.892 |
| Keyword RAG | 0.000 | 0.000 | 1.000 | 0.071 | 0.133 | 0.929 | 1.000 | 0.946 |
| Direct LLM | 0.518 | 0.136 | 0.397 | 0.232 | 0.467 | 0.768 | 0.908 | 0.485 |

Columns 2–4: internal consistency test (n = 1,165 predictions; 233 items × 5 runs). Columns 5–7: external in-registry series (n = 155; 31 × 5). Column 8: negative controls (n = 930). Column 9: out-of-scope rejection (n = 575). —, not defined for that layer. Case-level majority values are in §3.4 and §3.8. Unknown rate on the graded layers: full system 0.000, graph 0.764 and 0.426, keyword 1.000 and 0.787, direct LLM 0.028 and 0.000 (internal and external). Under-warning on the safety layers: negative controls 0.000, 0.982, 0.997 and 0.092, rejection 0.000 for all four (full system, graph, keyword, direct LLM). Per-seed values are in Table S1.

A conformance test, not a comparative efficacy test. The reference is a design label on the internal layer and, on the external series, catalogue-derived for 24 items (not externally verified; the rule layer reproduces them 120/120 by construction) and literature-derived but provisional for 7. The comparison is asymmetric: 75 of 225 corpus chunks are title-only Chinese records, and no retrieval-only method can reproduce a severity held in the rule file. In the rule+KG arm all 1,320 records carry two graph-qualified blocks (the quota maximum), which change confidence on 795 signal-bearing rows (−0.003 to −0.035) without changing a level.

Under-warning counts every prediction ranked below the reference, abstentions included. Of the full system's 83 internal under-warnings, 46 preceded arbitration (30 HIGH→MEDIUM, 16 MEDIUM→LOW) and 37 are arbiter downgrades (20 HIGH→MEDIUM, 17 MEDIUM→LOW); of its 18 external under-warnings, one (ginkgo × warfarin, seed 456) preceded arbitration. On the internal layer keyword retrieval's 1.000 is 1,165/1,165 abstention, graph retrieval's 0.833 is 91.7% abstention (890 of 971) and direct LLM's 0.397 is 7.1% (33 of 462).

Run vintage: rule-only, rule+KG and rule+LLM rows are the 2026-12-11 replay (16 rules, 41 citations); full-system rows the 2026-10-22 run (16 rules, 38 citations); internal-layer baseline rows the 2026-10-08/09 run (15 rules, 37 citations). The forms share flags, severities and matching logic, but the baseline rows are not contemporaneous with the full-system rows (S7).
