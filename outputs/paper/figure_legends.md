---

**Figure 1. A deterministic rule layer owns the grade; retrieval and the LLM are bounded reviewers.**
Queries resolve against 133 food/herb entries and 62 drugs (55 ophthalmic, 7 oral). Unregistered
entities return UNKNOWN (1). The rule engine (16 rules, 41 citations) owns the grade (2). Retrieval
supplies evidence only, and the arbiter moves the level at most one grade, never from HIGH to LOW
(3). Reports carry the grade, rule IDs, evidence chunks and the chain (4).

---

**Figure 2. A worked example: screening report and five-stage trace.**
(a) Report for ginkgo biloba × warfarin with no patient factors: HIGH, confidence 0.283, one fired
rule (ginkgo–anticoagulant bleeding, MEDIUM), five evidence chunks (two from the knowledge graph;
grades B/C). (b) The same case through Query → Rule layer → Evidence → LLM arbiter → Report. The
arbiter raises MEDIUM to HIGH by one grade in four of five runs. Reference: HIGH (literature case,
PMID 10994537), unverifiable from the material supplied (§3.8; Supplement S3).

---

**Figure 3. Evaluation layers differ in size and meaning, so pooled accuracy is meaningless.**
(a) Cases per evaluation layer; the external series comprises 7 case reports and 24 registry-scope
pairs. (b) Reference-grade shares (HIGH/MEDIUM/LOW). The negative-control and rejection layers carry
no risk grade by design.

---

**Figure 4. The arbiter changes one prediction in six and never leaves the ±1 corridor.**
(a) Rule level (rows) versus final level (columns), 155 predictions: 6 HIGH→MEDIUM, 11
MEDIUM→LOW, 9 MEDIUM→HIGH. Every change stays within one grade, and none ends above HIGH or
ungraded. (b) Cases changed per run (mean 5.2 of 31), the source of the 0.806–0.935 spread.

---

**Figure 5. Mingmu and three baselines on the internal consistency test and external in-registry series.**
(a) Record-level high-risk sensitivity (mean ± SD, five seeds) on the internal consistency test
(n = 233) and the external series (31 × 5 runs). (b) Confusion matrix of the full system, five runs
pooled (n = 155; rows reference, columns predicted): 137/155 exact, all off-diagonal mass a
downgrade, never a false HIGH. (c) Exact four-level accuracy on 7 published case reports (orange;
35 predictions) and 24 registry-scope pairs (blue; 120 predictions; catalogue-derived, not
externally verified). (d) Run-to-run stability: dots, five runs; diamond, mean. Exact McNemar on
case-level majority, Holm-corrected; Wilson intervals for small subsets.

---

**Figure 6. Predicted-level composition of each method on the external in-registry series.**
Shares of 155 predictions graded HIGH, MEDIUM, LOW or UNKNOWN (reference: 75 HIGH, 80 MEDIUM). The
full system never abstains and emits no false HIGH; direct LLM emits mostly LOW; graph retrieval
abstains on 66/155 (43%) and keyword retrieval on 122/155 (79%). Pooled for transparency only; §3.8 reports the subsets separately.

Figure files: 600 dpi LZW TIFF in `outputs/submission/UPLOAD_SET/02_Figures/`; Figure 1
`figure1_architecture`; Figure 2 `figure2_worked_example`; Figure 3 `figure3_evaluation_design`;
Figure 4 `figure4_arbiter_behaviour`; Figure 5 `figure5_performance`; Figure 6
`figure6_failure_modes`; the stems are filenames, not figure numbers.
