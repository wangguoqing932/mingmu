# Table 6. Component ablation (five configurations, v2.4 re-run)

| Configuration | Layer | Predictions | Accuracy | Sensitivity (HIGH) | Under-warning |
|---|---|---|---|---|---|
| rule_only (deterministic) | intval | 1165 | 0.927 | 0.887 | 0.047 |
| rule_only (deterministic) | inscope | 155 | 0.935 | 0.867 | 0.065 |
| rule+KG (no arbiter) | intval | 1165 | 0.927 | 0.887 | 0.047 |
| rule+KG (no arbiter) | inscope | 155 | 0.935 | 0.867 | 0.065 |
| KG-only (graph-RAG answering) | intval | 1165 | 0.127 | 0.377 | 0.833 |
| KG-only (graph-RAG answering) | inscope | 0 |  |  |  |
| LLM-only (direct answering) | intval | 1165 | 0.518 | 0.136 | 0.397 |
| LLM-only (direct answering) | inscope | 0 |  |  |  |
| full system | intval | 1165 | 0.862 | 0.811 | 0.071 |
| full system | inscope | 155 | 0.884 | 0.907 | 0.116 |

**Catalogue-consistency conformance test, not a comparative efficacy test.** The reference is rule-derived for both layers (design label for intval; for the in-scope series 7 literature-derived cases plus 24 catalogue-derived cases whose reference is the rule file's own severity, not externally verified), so agreement measures reproduction of the rule file and component behaviour, not clinical efficacy or safety; no difference between configurations is read as a comparative claim. rule_only and rule_kg are deterministic at the grading level (no arbiter); they reproduce their pre-fix gradings exactly. kg_only reuses the graph-RAG baseline runs and llm_only the direct-LLM runs; full is the v2.4 re-run. n = predictions (31 cases × 5 runs on inscope, 233 cases × 5 seeds on intval). Part of the Chinese-language evidence is bibliographic-level (titles only), which caps the retrieval and direct-answering rows.
