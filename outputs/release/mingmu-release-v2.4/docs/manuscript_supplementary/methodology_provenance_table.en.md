# Supplementary S7. Methodology provenance table

> Binding between the evaluation evidence and the rule files. Snapshot files are byte-exact (including line endings). Hashes are the first 8 characters of the SHA-256 of the checked-out (CRLF) form unless marked "LF blob": `9ea0bd41` and `7d4e9406` are CRLF-checkout values, and `7db0ef18` is the LF-blob value of the same evaluated file.

| Evaluation evidence | Rule file | SHA-256 | git commit | Main outputs |
|---|---|---|---|---|
| **Baseline rows of the 2026-10-08/09 frozen baseline run (intval, negative-control and rejection layers; Table 4 baseline values: `kg_only` 12.7%, `llm_only` 51.8%)** — in the ablation this form supplies the intval `kg_only`/`llm_only` arms | `configs/rules.yaml` at `8387652` (baseline form; 15 rules / 37 citations); archived copy `reviewer_package/rules/snapshot_rules_7d4e9406.yaml` | `7d4e9406` (CRLF checkout; LF blob `94daccfa…`) | `8387652` | `outputs/baseline_predictions.jsonl` (`lightrag` = `kg_only`, `pure_llm` = `llm_only`, `naive_rag` = keyword RAG; 1,165 intval + 930 negval + 575 layer1 = 2,670 rows each); the LightRAG index was built against this snapshot and was not rebuilt |
| **LLM-scored full-system results and the in-scope baseline arms in the paper (2026-10-22)** — full system on all four layers (intval, negval, layer1, inscope); inscope `lightrag`/`naive_rag`/`pure_llm` baseline arms | `configs/rules.yaml` at `62be456` (evaluated form; 16 rules / 38 citations); archived copy `reviewer_package/rules/configs_rules.yaml` | `9ea0bd41` (CRLF checkout; LF blob `7db0ef18`) | `62be456` | `outputs/baseline_predictions.jsonl` (`full_system` rows, 2,825), `outputs/inscope31_baselines.jsonl` (155 rows per baseline method), `outputs/inscope31_full_multirun.jsonl`, and the delivered evaluation records under `reviewer_package/provenance/` and `reviewer_package/predictions/` (ablation, calibration, statistical inference, perturbation) |
| Delivered rule file (16 rules / 41 citations) | `configs/rules.yaml` (delivered form, 2026-12-10; `configs/rules.yaml` of the public snapshot); archived copies `outputs/release/mingmu-release-v2.4/configs/rules.yaml` and `reviewer_package/rules/rules_shipped.yaml` | `aea7e227` (CRLF) | delivered public snapshot (2026-12-14) | Figure 1 caption, the abstract's "41 citations: 30 formally verified, 11 authoritative" statement, Supplement S2 (rule–evidence map), and the 2026-12-11 replay of `rule_only`, `rule_kg` (rule+KG) and `rule_llm` (rule+LLM) in `reviewer_package/predictions/ablation_predictions.jsonl` (3,960 rows; 1,320 rows per arm: 1,165 intval + 155 inscope) |

**Commit note.** `8387652` (baseline form) and `62be456` (evaluated form) are development-history commits cited by this table; their rule files are preserved byte-for-byte in this deposit (`configs/snapshots/rules_7d4e9406.yaml`, `configs/snapshots/rules_evaluated_9ea0bd41.yaml`, `reviewer_package/rules/`), and byte identity is bound by the SHA-256 values above. The public repository snapshot (2026-12-14) carries the delivered 41-citation form (`aea7e227`) as `configs/rules.yaml` and the archived baseline and evaluated snapshots; the release archive contains the same tree.

**Run vintage.** The reported numbers come from three rule forms: the baseline form (`7d4e9406`) supplies the 2026-10-08/09 baseline rows, including the intval `kg_only`/`llm_only` arms of Table 4 (12.7% and 51.8%); the evaluated form (`9ea0bd41`) supplies the full-system rows and the inscope baseline arms (2026-10-22); the delivered form (`aea7e227`) supplies the Figure 1 caption, Supplement S2 and the 2026-12-11 replay, and does not change the 2026-10-22 full-system predictions. This attribution is run vintage, not per-row rule dependence: the direct-LLM and keyword-RAG baselines do not read `rules.yaml`. Per-arm provenance is recorded in the `config.reuse` and `config.provenance_by_arm` fields of `outputs/phase5_ablation.json`.

**§3.8 p-values** are reproducible from `reviewer_package/provenance/phase5_stat_inference.json` (2,253 B, SHA-256 `703c26ef…`): lightrag 16/0, raw p = 3.05 × 10⁻⁵; pure_llm 23/0, raw p = 2.38 × 10⁻⁷; naive_rag 28/0, raw p = 7.45 × 10⁻⁹; Holm-adjusted 3.1 × 10⁻⁵, 4.8 × 10⁻⁷ and 2.2 × 10⁻⁸, matching §3.8.

## Relationship between the evaluated and delivered forms

The delivered form differs from the evaluated form in citations and evidence only: two human studies added to the green-tea rule (PMID 19629461, prospective grapefruit–tacrolimus study; PMID 42226872, green-tea–tacrolimus case report) and the direct turmeric case report (Nayeri 2017, PMID 28104136), with the turmeric rationale's PMID corrected from the review (28734960) to the case. **Rule flags, severity, patient factors and matching logic are identical field for field**, and replay over the 31 external cases returns the same fired rules and levels (31/31). The knowledge-graph index predates the turmeric rule and was not rebuilt; it supplies evidence text, not grades.

## Retrieval-integration correction (2026-10-22)

A provenance audit found that the LightRAG adapter had not been connected in earlier evaluation rounds, so graph evidence never reached the arbitration context. After the correction, **all four layers were rerun in full**, and every full-system number in §3 comes from the 2026-10-22 four-layer rerun. The intval `kg_only`/`llm_only` baseline values in Table 4 (12.7% and 51.8%) are the 2026-10-08/09 frozen baseline rows, reused unchanged; the deterministic rule layer graded bit-for-bit identically before and after the correction.

## LLM endpoints behind the scored predictions

- **The three baseline arms in `outputs/baseline_predictions.jsonl`** (`pure_llm`, `naive_rag`, `lightrag`; 2,670 rows each) are the frozen 2026-10-08/09 baseline run, produced on the retired DeepSeek-v4.1-flash gateway before the switch to GLM.
- **The 31-case series' baseline arms in `outputs/inscope31_baselines.jsonl`** (155 rows per method) are a later run (2026-10-22); the file records no endpoint.
- **The arbitration / full-system layer** records no endpoint in the deposited files, and neither do the 2026-12-11 `rule_llm` rows. This table therefore makes no single-endpoint statement. The blinded annotator is GLM-5.3-flash (Zhipu; paper §2.7); because the arbiter's endpoint is unrecorded, annotator–arbiter model independence cannot be assumed in either direction.

## Reproduction commands

The commands below are source-repository commands; the seven scripts they call and `outputs/phase5_metrics.json` are not included in the reviewer package or the release archive. The reported 2026-10-22 evaluation was scored at commit `62be456`. The `phase5_stat_inference.json` in the public snapshot is a superseded file; the regenerated file is `reviewer_package/provenance/phase5_stat_inference.json` (values above).

```bash
# Reported evaluation (2026-10-22); the LLM endpoint of the arbitration layer is not recorded in the prediction files — see the endpoint note above
python scripts/run_phase5_eval.py --full --methods full_system --allow-stale-index --workers 6 --out outputs/phase5_repro_predictions.jsonl
python scripts/run_inscope31_full_verify.py && python scripts/run_inscope31_full_multirun.py
python scripts/run_ablation.py --resume && python scripts/run_inscope31_baselines.py
python scripts/run_perturbation_v2.py --fresh && python scripts/run_perturbation_noise.py --fresh
```
