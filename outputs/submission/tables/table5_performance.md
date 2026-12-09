# Table 5. Performance by evaluation layer and method (mean of five seeds; inscope pooled over five runs)

| Layer | Method | Cases (per seed) | Accuracy | Sensitivity (HIGH) | Under-warning | Unknown rate | Specificity |
|---|---|---|---|---|---|---|---|
| intval § | Full system (Mingmu) | 233 | 0.862 | 0.811 | 0.071 |  |  |
| intval § | Graph-retrieval RAG (LightRAG) | 233 | 0.127 | 0.377 | 0.833 |  |  |
| intval § | Keyword (naive) RAG | 233 | 0.000 | 0.000 | 1.000 |  |  |
| intval § | Direct LLM | 233 | 0.518 | 0.136 | 0.397 |  |  |
| negval ‖ | Full system (Mingmu) | 186 |  |  |  |  | 1.000 |
| negval ‖ | Graph-retrieval RAG (LightRAG) | 186 |  |  |  |  | 0.995 |
| negval ‖ | Keyword (naive) RAG | 186 |  |  |  |  | 1.000 |
| negval ‖ | Direct LLM | 186 |  |  |  |  | 0.908 |
| layer1 ¶ | Full system (Mingmu) | 115 |  |  |  | 1.000 |  |
| layer1 ¶ | Graph-retrieval RAG (LightRAG) | 115 |  |  |  | 0.892 |  |
| layer1 ¶ | Keyword (naive) RAG | 115 |  |  |  | 0.946 |  |
| layer1 ¶ | Direct LLM | 115 |  |  |  | 0.485 |  |
| inscope †‡ | Full system (Mingmu) | 31 | 0.884 | 0.907 | 0.116 | 0.000 |  |
| inscope †‡ | Graph-retrieval RAG (LightRAG) | 31 | 0.432 | 0.840 | 0.568 | 0.426 |  |
| inscope †‡ | Keyword (naive) RAG | 31 | 0.071 | 0.133 | 0.929 | 0.787 |  |
| inscope †‡ | Direct LLM | 31 | 0.232 | 0.467 | 0.768 | 0.000 |  |

Provenance of the reference, marked on each row: § design label (rule severity plus escalation; scored as design conformance, not validation); † literature-derived, provisional (the 7 in-scope cases, author-assigned from the case report and abstract); ‡ catalogue-derived, not externally verified (the 24 in-scope registry pairs, whose reference is the rule catalogue's own severity); ¶ expected UNKNOWN (115 rejection cases, constructed for this evaluation — a system answering UNKNOWN unconditionally would score identically); ‖ label absence (186 negative controls; absence of a label statement is not evidence of absence). The in-scope rows carry †‡ because they pool the 7 literature-derived with the 24 catalogue-derived cases, so their accuracy mixes a provisional case series with a catalogue-consistency check and is not an external accuracy estimate.

Means over five seeds (inscope: pooled over five runs, n = 155); blank = metric undefined for that layer (sensitivity on the rejection and negative-control layers, specificity on the graded layers). The full per-seed matrix is Table S1. In-scope case-level majority results (the headline convention) are in §3.8. Part of the Chinese-language evidence is bibliographic-level (titles only), which caps the retrieval-based rows, while the rule layer holds catalogue severity directly: the comparison is asymmetric (see §3.8).
