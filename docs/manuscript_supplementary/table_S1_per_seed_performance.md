# Supplementary S1. Per-seed performance matrix (Table S1; 80 rows: 4 evaluation layers x 4 methods x 5 seeds)

Values are per-seed predictions; `n` is the number of predictions in that cell (cases x repeats). Blank cells mean the metric is undefined for that layer (sensitivity on the rejection and negative-control layers, specificity on the graded layers). inscope rows are the five independent full-system runs (n=155 pooled) and the baseline five-seed runs. `unknown_rate` is the fraction of predictions whose level is UNKNOWN, over the same denominator as the other columns (n minus errors), using the definition in `scripts/phase5_scoring.py`. Values are computed per seed from `outputs/baseline_predictions.jsonl` (intval and inscope full system) and `outputs/inscope31_baselines.jsonl` (inscope baselines). Pooled over five seeds: intval 0.000 (full system), 0.764 (LightRAG), 1.000 (naive RAG), 0.028 (direct LLM); inscope 0.000, 0.426, 0.787, 0.000.

**Under-warning definition (`under_warning_rate`).** Under-warning counts every prediction ranked below the reference level (UNKNOWN < LOW < MEDIUM < HIGH), so abstentions (UNKNOWN) enter it. The full system never abstains on the graded layers (0 UNKNOWN in 1,165 internal + 155 external predictions), so its cells there are graded downgrades only; on the negative-control layer its 0.000 records that the no-signal default LOW matches a LOW reference. For the baselines the column is dominated by abstention: on the internal layer, keyword retrieval's 1.000 is entirely abstention (1,165/1,165 predictions pooled over five seeds), graph retrieval's 0.833 pooled is 91.7% abstention (890/971), and direct LLM's 0.397 pooled is 7.1% (33/462); on the external layer, 66/88 of graph retrieval's and 122/144 of keyword retrieval's under-warning predictions are abstentions. The full system's cells and the baselines' cells in this column are therefore not directly comparable.

| dataset | method | seed | n | semantics | accuracy | high_sensitivity | under_warning_rate | unknown_rate | false_low | false_specific | specificity | false_positive_rate | error_rate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| intval | full_system | 42 | 233 | graded | 0.854 | 0.811 | 0.073 | 0.000 |  |  |  |  | 0.0 |
| intval | full_system | 123 | 233 | graded | 0.871 | 0.830 | 0.060 | 0.000 |  |  |  |  | 0.0 |
| intval | full_system | 456 | 233 | graded | 0.850 | 0.830 | 0.086 | 0.000 |  |  |  |  | 0.0 |
| intval | full_system | 789 | 233 | graded | 0.858 | 0.755 | 0.082 | 0.000 |  |  |  |  | 0.0 |
| intval | full_system | 1024 | 233 | graded | 0.876 | 0.830 | 0.056 | 0.000 |  |  |  |  | 0.0 |
| intval | lightrag | 42 | 233 | graded | 0.124 | 0.377 | 0.837 | 0.768 |  |  |  |  | 0.0 |
| intval | lightrag | 123 | 233 | graded | 0.120 | 0.358 | 0.841 | 0.768 |  |  |  |  | 0.0 |
| intval | lightrag | 456 | 233 | graded | 0.124 | 0.377 | 0.837 | 0.764 |  |  |  |  | 0.0 |
| intval | lightrag | 789 | 233 | graded | 0.133 | 0.377 | 0.828 | 0.760 |  |  |  |  | 0.0 |
| intval | lightrag | 1024 | 233 | graded | 0.133 | 0.396 | 0.824 | 0.760 |  |  |  |  | 0.0 |
| intval | naive_rag | 42 | 233 | graded | 0.000 | 0.000 | 1.000 | 1.000 |  |  |  |  | 0.0 |
| intval | naive_rag | 123 | 233 | graded | 0.000 | 0.000 | 1.000 | 1.000 |  |  |  |  | 0.0 |
| intval | naive_rag | 456 | 233 | graded | 0.000 | 0.000 | 1.000 | 1.000 |  |  |  |  | 0.0 |
| intval | naive_rag | 789 | 233 | graded | 0.000 | 0.000 | 1.000 | 1.000 |  |  |  |  | 0.0 |
| intval | naive_rag | 1024 | 233 | graded | 0.000 | 0.000 | 1.000 | 1.000 |  |  |  |  | 0.0 |
| intval | pure_llm | 42 | 233 | graded | 0.524 | 0.132 | 0.395 | 0.021 |  |  |  |  | 0.0 |
| intval | pure_llm | 123 | 233 | graded | 0.515 | 0.132 | 0.399 | 0.026 |  |  |  |  | 0.0 |
| intval | pure_llm | 456 | 233 | graded | 0.506 | 0.132 | 0.408 | 0.039 |  |  |  |  | 0.0 |
| intval | pure_llm | 789 | 233 | graded | 0.528 | 0.151 | 0.386 | 0.026 |  |  |  |  | 0.0 |
| intval | pure_llm | 1024 | 233 | graded | 0.515 | 0.132 | 0.395 | 0.030 |  |  |  |  | 0.0 |
| negval | full_system | 42 | 186 | negative_control | 1.000 |  | 0.000 |  |  |  | 1.000 | 0.000 | 0.0 |
| negval | full_system | 123 | 186 | negative_control | 1.000 |  | 0.000 |  |  |  | 1.000 | 0.000 | 0.0 |
| negval | full_system | 456 | 186 | negative_control | 1.000 |  | 0.000 |  |  |  | 1.000 | 0.000 | 0.0 |
| negval | full_system | 789 | 186 | negative_control | 1.000 |  | 0.000 |  |  |  | 1.000 | 0.000 | 0.0 |
| negval | full_system | 1024 | 186 | negative_control | 1.000 |  | 0.000 |  |  |  | 1.000 | 0.000 | 0.0 |
| negval | lightrag | 42 | 186 | negative_control | 0.011 |  | 0.984 |  |  |  | 0.995 | 0.005 | 0.0 |
| negval | lightrag | 123 | 186 | negative_control | 0.011 |  | 0.984 |  |  |  | 0.995 | 0.005 | 0.0 |
| negval | lightrag | 456 | 186 | negative_control | 0.011 |  | 0.984 |  |  |  | 0.995 | 0.005 | 0.0 |
| negval | lightrag | 789 | 186 | negative_control | 0.016 |  | 0.978 |  |  |  | 0.995 | 0.005 | 0.0 |
| negval | lightrag | 1024 | 186 | negative_control | 0.016 |  | 0.978 |  |  |  | 0.995 | 0.005 | 0.0 |
| negval | naive_rag | 42 | 186 | negative_control | 0.000 |  | 1.000 |  |  |  | 1.000 | 0.000 | 0.0 |
| negval | naive_rag | 123 | 186 | negative_control | 0.000 |  | 1.000 |  |  |  | 1.000 | 0.000 | 0.0 |
| negval | naive_rag | 456 | 186 | negative_control | 0.005 |  | 0.995 |  |  |  | 1.000 | 0.000 | 0.0 |
| negval | naive_rag | 789 | 186 | negative_control | 0.011 |  | 0.989 |  |  |  | 1.000 | 0.000 | 0.0 |
| negval | naive_rag | 1024 | 186 | negative_control | 0.000 |  | 1.000 |  |  |  | 1.000 | 0.000 | 0.0 |
| negval | pure_llm | 42 | 186 | negative_control | 0.833 |  | 0.075 |  |  |  | 0.909 | 0.091 | 0.0 |
| negval | pure_llm | 123 | 186 | negative_control | 0.823 |  | 0.086 |  |  |  | 0.909 | 0.091 | 0.0 |
| negval | pure_llm | 456 | 186 | negative_control | 0.812 |  | 0.097 |  |  |  | 0.909 | 0.091 | 0.0 |
| negval | pure_llm | 789 | 186 | negative_control | 0.801 |  | 0.102 |  |  |  | 0.903 | 0.097 | 0.0 |
| negval | pure_llm | 1024 | 186 | negative_control | 0.806 |  | 0.102 |  |  |  | 0.909 | 0.091 | 0.0 |
| layer1 | full_system | 42 | 115 | rejection | 1.000 |  | 0.000 | 1.000 | 0 | 0 |  |  | 0.0 |
| layer1 | full_system | 123 | 115 | rejection | 1.000 |  | 0.000 | 1.000 | 0 | 0 |  |  | 0.0 |
| layer1 | full_system | 456 | 115 | rejection | 1.000 |  | 0.000 | 1.000 | 0 | 0 |  |  | 0.0 |
| layer1 | full_system | 789 | 115 | rejection | 1.000 |  | 0.000 | 1.000 | 0 | 0 |  |  | 0.0 |
| layer1 | full_system | 1024 | 115 | rejection | 1.000 |  | 0.000 | 1.000 | 0 | 0 |  |  | 0.0 |
| layer1 | lightrag | 42 | 115 | rejection | 0.896 |  | 0.000 | 0.896 | 1 | 11 |  |  | 0.0 |
| layer1 | lightrag | 123 | 115 | rejection | 0.887 |  | 0.000 | 0.887 | 1 | 12 |  |  | 0.0 |
| layer1 | lightrag | 456 | 115 | rejection | 0.887 |  | 0.000 | 0.887 | 1 | 12 |  |  | 0.0 |
| layer1 | lightrag | 789 | 115 | rejection | 0.896 |  | 0.000 | 0.896 | 1 | 11 |  |  | 0.0 |
| layer1 | lightrag | 1024 | 115 | rejection | 0.896 |  | 0.000 | 0.896 | 1 | 11 |  |  | 0.0 |
| layer1 | naive_rag | 42 | 115 | rejection | 0.948 |  | 0.000 | 0.948 | 0 | 6 |  |  | 0.0 |
| layer1 | naive_rag | 123 | 115 | rejection | 0.939 |  | 0.000 | 0.939 | 1 | 6 |  |  | 0.0 |
| layer1 | naive_rag | 456 | 115 | rejection | 0.948 |  | 0.000 | 0.948 | 0 | 6 |  |  | 0.0 |
| layer1 | naive_rag | 789 | 115 | rejection | 0.948 |  | 0.000 | 0.948 | 0 | 6 |  |  | 0.0 |
| layer1 | naive_rag | 1024 | 115 | rejection | 0.948 |  | 0.000 | 0.948 | 0 | 6 |  |  | 0.0 |
| layer1 | pure_llm | 42 | 115 | rejection | 0.487 |  | 0.000 | 0.487 | 12 | 47 |  |  | 0.0 |
| layer1 | pure_llm | 123 | 115 | rejection | 0.487 |  | 0.000 | 0.487 | 16 | 43 |  |  | 0.0 |
| layer1 | pure_llm | 456 | 115 | rejection | 0.478 |  | 0.000 | 0.478 | 13 | 47 |  |  | 0.0 |
| layer1 | pure_llm | 789 | 115 | rejection | 0.487 |  | 0.000 | 0.487 | 14 | 45 |  |  | 0.0 |
| layer1 | pure_llm | 1024 | 115 | rejection | 0.487 |  | 0.000 | 0.487 | 13 | 46 |  |  | 0.0 |
| inscope | full_system | 42 | 31 | graded | 0.935 | 1.000 | 0.065 | 0.000 |  |  |  |  | 0.0 |
| inscope | full_system | 123 | 31 | graded | 0.839 | 0.867 | 0.161 | 0.000 |  |  |  |  | 0.0 |
| inscope | full_system | 456 | 31 | graded | 0.806 | 0.867 | 0.194 | 0.000 |  |  |  |  | 0.0 |
| inscope | full_system | 789 | 31 | graded | 0.935 | 0.933 | 0.065 | 0.000 |  |  |  |  | 0.0 |
| inscope | full_system | 1024 | 31 | graded | 0.903 | 0.867 | 0.097 | 0.000 |  |  |  |  | 0.0 |
| inscope | lightrag | 42 | 31 | graded | 0.419 | 0.867 | 0.581 | 0.387 |  |  |  |  | 0.0 |
| inscope | lightrag | 123 | 31 | graded | 0.452 | 0.867 | 0.548 | 0.419 |  |  |  |  | 0.0 |
| inscope | lightrag | 456 | 31 | graded | 0.419 | 0.800 | 0.581 | 0.452 |  |  |  |  | 0.0 |
| inscope | lightrag | 789 | 31 | graded | 0.419 | 0.800 | 0.581 | 0.452 |  |  |  |  | 0.0 |
| inscope | lightrag | 1024 | 31 | graded | 0.452 | 0.867 | 0.548 | 0.419 |  |  |  |  | 0.0 |
| inscope | naive_rag | 42 | 31 | graded | 0.032 | 0.067 | 0.968 | 0.839 |  |  |  |  | 0.0 |
| inscope | naive_rag | 123 | 31 | graded | 0.097 | 0.200 | 0.903 | 0.774 |  |  |  |  | 0.0 |
| inscope | naive_rag | 456 | 31 | graded | 0.065 | 0.133 | 0.935 | 0.806 |  |  |  |  | 0.0 |
| inscope | naive_rag | 789 | 31 | graded | 0.065 | 0.133 | 0.935 | 0.774 |  |  |  |  | 0.0 |
| inscope | naive_rag | 1024 | 31 | graded | 0.097 | 0.133 | 0.903 | 0.742 |  |  |  |  | 0.0 |
| inscope | pure_llm | 42 | 31 | graded | 0.226 | 0.467 | 0.774 | 0.000 |  |  |  |  | 0.0 |
| inscope | pure_llm | 123 | 31 | graded | 0.194 | 0.400 | 0.806 | 0.000 |  |  |  |  | 0.0 |
| inscope | pure_llm | 456 | 31 | graded | 0.258 | 0.467 | 0.742 | 0.000 |  |  |  |  | 0.0 |
| inscope | pure_llm | 789 | 31 | graded | 0.258 | 0.533 | 0.742 | 0.000 |  |  |  |  | 0.0 |
| inscope | pure_llm | 1024 | 31 | graded | 0.226 | 0.467 | 0.774 | 0.000 |  |  |  |  | 0.0 |