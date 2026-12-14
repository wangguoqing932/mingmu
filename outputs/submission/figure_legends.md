---

**Figure 1. A deterministic rule layer owns the grade; retrieval and the LLM are bounded reviewers.**
Architecture. Queries resolve against 133 food/herb entries and 62 drugs (55 ophthalmic, 7 oral);
unregistered entities return UNKNOWN (1). The rule engine (16 rules, 41 citations) owns the grade
(2); retrieval supplies evidence only (lower layer); the arbiter moves the level at most one grade, never
HIGH to LOW (3); reports carry the grade, rule IDs, evidence chunks and the chain (4). Schematic; no
statistics.

---

**Figure 2. A worked example: screening report and five-stage trace.**
(a) The report as displayed for ginkgo biloba × warfarin with no patient factors: final level
HIGH, confidence 0.283, one fired rule (ginkgo–anticoagulant bleeding, baseline MEDIUM), five
evidence chunks (two from the knowledge graph, grades B/C), and the rule-to-arbiter chain.
(b) The same case through Query → Rule layer → Evidence → LLM arbiter → Report; the arbiter
raises MEDIUM to HIGH by one grade, an upgrade reproduced in four of five runs. Reference level
HIGH (literature case, PMID 10994537); the rule-only output would be MEDIUM. That HIGH reference
cannot be verified from the material supplied: the record is indexed as a Case Report, but its
abstract carries no case detail and the full text is not openly retrievable (§3.8; Supplement S3).

---

**Figure 3. Evaluation layers differ by an order of magnitude in size and meaning, so pooled accuracy is meaningless.**
(a) Cases per layer: development 321, internal consistency 233, negative controls 186, rejection
115, external series 31 (7 case reports + 24 registry-scope pairs). (b) Reference-grade shares
(HIGH/MEDIUM/LOW): development 19/27/54%, consistency 23/23/55%, external 48/52/0%; the
negative-control and rejection layers carry no risk grade by design.

---

**Figure 4. The arbiter changes one prediction in six and never leaves the ±1 corridor.**
(a) Rule level (rows) versus final level (columns), 155 predictions: 6 HIGH→MEDIUM, 11
MEDIUM→LOW, 9 MEDIUM→HIGH; none above HIGH or ungraded. (b) Cases changed per run (4, 7, 6, 4, 5
of 31; mean 5.2), source of the 0.806–0.935 spread.

---

**Figure 5. Mingmu and three baselines on the internal consistency test and external in-registry series, subsets shown separately.**
(a) Record-level high-risk sensitivity (mean ± SD, five seeds) on the internal consistency test (n = 233) and
external series (31 × 5 runs). (b) Confusion matrix, full system, five runs pooled (n = 155; record level): rows
reference, columns predicted; diagonal exact agreement 137/155, all off-diagonal mass a downgrade,
never a false HIGH. (c) Exact four-level accuracy on 7 published case reports (orange; 35
predictions; literature-derived) and 24 registry-scope pairs (blue; 120 predictions;
catalogue-derived, not externally verified). (d) Run-to-run stability: dots, five runs; diamond,
their mean. Statistics: exact McNemar on case-level five-seed majority with Holm correction; Wilson
intervals for small subsets.

---

**Figure 6. Predicted-level composition of each method on the external in-registry series.**
Shares of 155 predictions graded HIGH, MEDIUM, LOW or UNKNOWN (reference: 75 HIGH, 80 MEDIUM). The
full system stays graded (68/76/11/0); direct LLM answering emits 82 LOW; graph and keyword
retrieval abstain on 66 and 122. Pooled for transparency only; §3.8 reports the subsets separately.

Figure files: as uploaded in `outputs/submission/UPLOAD_SET/02_Figures/` (600 dpi LZW TIFF):
Figure 1 `figure1_architecture`; Figure 2 `figure2_worked_example`; Figure 3
`figure3_evaluation_design`; Figure 4 `figure4_arbiter_behaviour`; Figure 5 `figure5_performance`;
Figure 6 `figure6_failure_modes`. The stems are in display order and are filenames only, not
figure numbers; the displayed number is the one in the caption.

---

## Figure number to file mapping

Uploaded files are under `outputs/submission/UPLOAD_SET/02_Figures/` (`.tiff`, 600 dpi LZW). The
stems are in display order.

| Figure | Uploaded file stem | Format |
|---|---|---|
| Figure 1 | `figure1_architecture` | `.tiff` |
| Figure 2 | `figure2_worked_example` | `.tiff` |
| Figure 3 | `figure3_evaluation_design` | `.tiff` |
| Figure 4 | `figure4_arbiter_behaviour` | `.tiff` |
| Figure 5 | `figure5_performance` | `.tiff` |
| Figure 6 | `figure6_failure_modes` | `.tiff` |
