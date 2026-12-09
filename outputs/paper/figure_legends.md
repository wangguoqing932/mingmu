---

**Figure 1. A deterministic rule layer owns the grade; retrieval and the LLM are bounded reviewers.**
Architecture of Mingmu, a three-layer decision-support system for food–drug interaction
screening in glaucoma pharmacotherapy.

Queries (food/herb, drug, optional patient factors) resolve against 133 food/herb entries, 62
ophthalmic drugs (38 class labels); unregistered entities return UNKNOWN (stage 1). The rule
engine (16 rules, 38 verified citations, shipped file SHA-256 9ea0bd41) owns the grade (stage
2). Retrieval supplies evidence only: 225 curated chunks (A×5 > E×1) and a LightRAG knowledge graph
(1,867 nodes / 2,342 edges, v2.2 snapshot) filling at most two of five slots (stage 2a–2b).
The arbiter moves the level at most one grade, never HIGH to LOW; a safety floor (v2.2)
blocks downgrading a HIGH reached via patient-factor escalation (stage 3). Reports carry final
grade, fired rule IDs, chunks [EV1]–[EV5], chain rule → arbiter → final (stage 4).

Statistics: not applicable (schematic); counts from registry and index artefacts.

Abbreviations: KG, knowledge graph; LLM, large language model; UNKNOWN, out-of-registry
answer, never reported as LOW; [EVn], evidence chunk n.

---

**Figure 2. Mingmu and three baselines on the internal consistency test and external in-registry series, subsets shown separately.**
Asymmetric benchmarking, not efficacy: the rule layer holds the catalogue's own severity, the
retrieval baselines only a bibliographic-level Chinese corpus.

(a) High-risk sensitivity (mean ± SD, five seeds), four methods, on the internal consistency
test (intval, n = 233) and external series (31 items × 5 runs). (b) Four-level confusion
matrix, full system, five runs pooled (n = 155): rows the reference level, columns the
predicted level; cells give counts and shares of all predictions, the diagonal exact agreement
(137/155), all off-diagonal mass a downgrade, never a false HIGH. (c) Exact four-level
accuracy on 7 published case reports (orange, 35 predictions, literature-derived reference)
and 24 registry-scope pairs (blue, 120 predictions, catalogue-derived reference, not
externally verified); the 24 measure conformance, not clinical correctness. (d) Run-to-run
stability: exact four-level accuracy per method on both layers; grey dots the five runs,
the coloured diamond their mean.

Statistics: mean ± SD across five seeds; n = 233 (intval), 31 × 5 = 155 predictions
(external series); two-sided exact McNemar on 31 case-level majority verdicts, **with Holm
correction over the three comparisons**; Wilson score intervals for the small-sample subset
proportions; 95% bootstrap CIs resample cases elsewhere (see source data).

Abbreviations: CI, confidence interval; HIGH / MEDIUM / LOW, the three risk grades; intval,
internal consistency test; SD, standard deviation.

---

**Figure 3. The arbiter changes one prediction in six and never leaves the ±1 corridor.**
Rule level before arbitration versus final level, external series (7 published case reports, 24
registry-scope pairs).

(a) Rows the rule level, columns the final level, 155 predictions; labels: count and row
share. Diagonal: 59/65 HIGH and 70/90 MEDIUM unchanged; 6 HIGH to MEDIUM, 11 MEDIUM to LOW,
9 MEDIUM to HIGH; none above HIGH or left ungraded. (b) Cases whose level changed per run
(4, 7, 6, 4, 5 of 31; mean 5.2), source of the 0.806–0.935 spread (§3.8).

Statistics: descriptive counts over 155 predictions (31 cases × 5 runs, inscope = external
in-registry case series); no test; spread reported as a range.

Abbreviations: HIGH / MEDIUM / LOW, the three risk grades; inscope, external in-registry case
series; UNKNOWN, out-of-registry answer (not produced in this layer).

---

**Figure 4. Evaluation layers differ by an order of magnitude in size and meaning, so pooled accuracy is meaningless.**
(a) Cases per layer: development 321, internal consistency test 233, negative-control pairs
186, out-of-scope rejection layer 115, external series 31 (7 published case reports + 24
registry-scope pairs). (b) HIGH / MEDIUM / LOW reference shares in the three graded layers:
development 19 / 27 / 54%, consistency test 23 / 23 / 55%, external series 48 / 52 / 0%; the
negative-control and rejection layers carry no risk grade by design.

Statistics: descriptive case counts; percentages are within-layer shares; no test applied.

Abbreviations: dev, development set; intval, internal consistency test; negval, negative-control
layer; layer1, out-of-scope rejection layer; inscope, external in-registry case series.

---

**Figure 5. Predicted-level composition of each method on the external in-registry series.**
The series mixes 7 published case reports (literature-derived reference) with 24
registry-scope pairs (catalogue-derived reference, not externally verified); pooled for
transparency only, §3.8 reporting subsets separately.

(a) One bar per method; segments give the share of 155 predictions graded HIGH, MEDIUM,
LOW or UNKNOWN, summing to 1.00. Reference grades: 75 HIGH, 80 MEDIUM. The full system stays
graded (68 HIGH, 76 MEDIUM, 11 LOW, 0 UNKNOWN); direct LLM answering emits 82 LOW (false
reassurance); graph retrieval abstains (UNKNOWN) on 66, keyword retrieval on 122 of 155.

Statistics: shares of 155 predictions per method (31 items × 5 runs); descriptive only.

Abbreviations: HIGH / MEDIUM / LOW / UNKNOWN, predicted risk level; RAG, retrieval-augmented
generation.

---

## Figure number to file mapping

Files are under `outputs/figures/`.

| Figure | File stem | Files |
|---|---|---|
| Figure 1 | `figure1_architecture` | `.svg` / `.pdf` / `.png` / `.tiff` |
| Figure 2 | `figure2_performance` | `.svg` / `.pdf` / `.png` / `.tiff` |
| Figure 3 | `figure3_arbiter_behaviour` | `.svg` / `.pdf` / `.png` / `.tiff` |
| Figure 4 | `figure4_evaluation_design` | `.svg` / `.pdf` / `.png` / `.tiff` |
| Figure 5 | `figure5_failure_modes` | `.svg` / `.pdf` / `.png` / `.tiff` |

Renders: `scripts/figures_v2.py` via `scripts/stamp_figure_numbers.py`.
