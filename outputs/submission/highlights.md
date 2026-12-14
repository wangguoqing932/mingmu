# Highlights

- **Scope-gate conformance on both refusal layers, not a safety claim.** The system answered
  UNKNOWN in 575/575 predictions on 115 out-of-scope queries (zero false LOW) and raised no
  alert in 930/930 predictions on 186 label-absence controls (specificity 1.00 by construction),
  against 48.5% and 90.8% for direct LLM answering. Both are tests of designed behaviour, and
  nothing follows about in-scope safety.
- **Case-level grading reported by subset, not as one accuracy.** On 7 published case reports
  (literature-derived, provisional reference) the system reached 7/7 at case-level majority
  (32/35 predictions) against 6/7, 4/7 and 0/7 for graph retrieval, direct LLM and keyword
  retrieval, a difference not resolvable at n = 7; on 24 registry-scope pairs (catalogue-derived
  reference, not externally verified) the rule layer scored 24/24 by construction and the full
  system 23/24. The pooled 30/31 mixes the two and supports no comparative claim.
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
