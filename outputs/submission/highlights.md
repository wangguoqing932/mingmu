# Highlights

- **Scope-gate conformance on both refusal layers, not a safety claim.** The system answered
  UNKNOWN in 575/575 predictions on 115 out-of-scope queries (zero false LOW) and raised no
  alert in 930/930 predictions on 186 label-absence controls (specificity 1.00 by construction),
  against 48.5% and 90.8% for direct LLM answering. Both are tests of designed behaviour, and
  nothing follows about in-scope safety.
- **Case-level grading that retrieval and LLMs do not deliver.** 96.8% (30/31) at case-level
  majority over five runs (per-run 0.806–0.935; pooled 137/155 predictions, 0.884), versus
  case-level majorities of 45.2% (14/31), 22.6% (7/31) and 6.5% (2/31) for graph retrieval,
  direct LLM and keyword retrieval on the same 31 items (record level 43.2%, 23.2%, 7.1%).
- **Ablation locates the grading authority.** The deterministic rule layer alone reaches 92.7%
  conformance (sensitivity 0.887) against 87.6% (0.811) for the full system, rule+KG being
  grading-identical to rules alone, while graph-only retrieval reaches 12.7% and direct LLM
  51.8% on the consistency test.
- **A reusable four-semantics evaluation design.** Each dataset is scored only for the
  claim its provenance can support, with every failure dissected in a root-cause table.
- **Full failure disclosure.** A retracted calibration attempt (raw ECE 0.680), an archived
  six-feature logistic recalibration reported for transparency only (ECE 0.082; not deployed,
  not on the inference path), a normalization security fix, and arbiter instability are
  reported rather than hidden.
