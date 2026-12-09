# Supplementary S7. Methodology version table

> Binding between evaluation evidence and rule snapshots. Snapshot files are byte-exact (including line endings), and hashes are the first 8 characters of the SHA-256.
> Note: git blobs are stored with LF while the working tree is checked out as CRLF — hashes must be computed on the **checked-out form** (`git show <commit>:configs/rules.yaml | unix2dos | sha256sum`).

| Evaluation evidence | Rule snapshot | SHA-256 | git commit | Main outputs |
|---|---|---|---|---|
| ~~intval/negval/layer1 v2.2 frozen five seeds (v2.1–v2.3 history)~~ | `configs/snapshots/rules_7d4e9406.yaml` | `7d4e9406` | `8387652` | Superseded by the v2.4 full rerun; kept for historical archive only |
| ~~inscope-31 v2.3 re-evaluation (pre-fix rounds)~~ | `configs/snapshots/rules_353431ee.yaml` | `353431ee` | `f238491` | Superseded by the v2.4 full rerun; kept for historical archive only |
| Delivered rules file (author-format citations; 16 rules / 38 citations) | `configs/rules.yaml` | `9ea0bd41` | `62be456` | Figure 1 caption, the "38 verified citations" statement in the abstract, Appendix A |
| **All scoring results in the paper (v2.4 full rerun, 2026-10-22)** | `configs/rules.yaml` | `9ea0bd41` | `62be456` | `outputs/baseline_predictions.jsonl` (10,835 lines), `inscope31_full_multirun.{jsonl,_summary.json}`, `inscope31_baselines.{jsonl,_metrics.json}`, `ablation_predictions.jsonl`, `phase5_{metrics,ablation,stat_inference,calibration_v24,perturbation_v2,perturbation_noise_variants}.json` |

## Semantic relationships between snapshots

- `7d4e9406 → 353431ee`: +1 rule (turmeric_cyp3a4_immunosuppressant) + expanded turmeric flags. This is the substance of the fix for the catalogue coverage gap described in §3.8.
- `353431ee → 9ea0bd41`: citation-metadata changes only (literature citations rewritten to author-year format; the sjw rule already carried its second citation PMID:28885074 in `353431ee`, and no citation was added or removed). **Rule flags / severity / patient factors / rule bodies are identical field by field** (verified with `scripts/verify_rule_snapshots.py`), and grading behaviour is equivalent.
- The knowledge-graph index was built at `7d4e9406`; the v2.4 rerun did not rebuild the index (the staleness is disclosed in the paper's Limitations; graph retrieval supplied evidence text rather than grades).

## v2.4 retrieval-integration fix (2026-10-22)

A provenance audit of the project against the paper (`docs/PROJECT_VS_PAPER_AUDIT.md`) found that in every round from v2.1 to v2.3 the LightRAG adapter was never connected in the evaluated pipeline (`SafetyAgent(lightrag=None)`), so graph evidence never reached the arbitration context. After the fix (quota consolidation + a `query_context` fast path + a query-level on-disk cache `data/processed/kg_query_cache.jsonl`), **all four layers were rerun in full**, and every number in §3 of the paper comes from the rerun outputs (system version `mingmu-screening v2.4`; see the `system_version` and `kg_evidence_count` fields of each prediction line). The deterministic rule layer (rule_only/rule_kg) graded bit-for-bit identically to before the fix (Table 6), showing that the fix affected only the graph-evidence integration path.

## Reproduction commands

```bash
# Verify snapshot hashes
sha256sum configs/snapshots/rules_353431ee.yaml   # 353431ee…
# Re-extract from git history (CRLF form, byte-identical to the working tree at evaluation time)
git show f238491:configs/rules.yaml | unix2dos > configs/snapshots/rules_353431ee.yaml
# v2.4 rerun (GOAT/GLM endpoints)
python scripts/run_phase5_eval.py --full --methods full_system --allow-stale-index --workers 6
python scripts/run_inscope31_full_verify.py && python scripts/run_inscope31_full_multirun.py
python scripts/run_ablation.py && python scripts/run_inscope31_baselines.py
python scripts/run_perturbation_v2.py --fresh && python scripts/run_perturbation_noise.py --fresh
python scripts/run_calibration_v24.py
```
