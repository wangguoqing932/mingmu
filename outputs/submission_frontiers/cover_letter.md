# Cover letter

**To:** The Editors, Frontiers in Pharmacology

**Article type:** Original Research

**Title:** Mingmu: rule-based food–drug interaction screening in glaucoma pharmacotherapy

Dear Editors,

We submit the enclosed manuscript for consideration as an Original Research article in
Frontiers in Pharmacology.

**What the paper reports.** Mingmu is a decision support system for food–drug interaction
(FDI) screening in glaucoma pharmacotherapy. Grading authority sits in a small,
citation-backed deterministic rule layer (16 rules, 38 verified citations). A knowledge
graph supplies traceable evidence, and a large language model is confined to bounded
arbitration: it may move the rule-derived grade by at most one level and cannot downgrade a
HIGH verdict that rests on patient factors. Every report is auditable to rule identifiers,
evidence chunks and an arbitration chain.

**Headline results.** On two independent literature layers the safety behaviour was
complete: all 115 out-of-scope queries were refused (100% UNKNOWN, zero false LOW) and all
186 negative controls stayed silent (specificity 1.00), against 48.5% and 90.8% for direct
LLM answering. Consistency conformance was 0.876 (95% CI 0.833–0.914), with high-risk
sensitivity 0.811. We are deliberately conservative about external grading: the external
series contains seven published case reports and 24 constructed registry-scope pairs, which
we report separately. On the seven cases the system is correct 7/7 at case-level majority,
and with seven cases we make no comparative claim. The manuscript also reports its own
failure record: a retracted calibration attempt, a normalization security fix, a
retrieval-integration repair with a full re-run, and an arbiter-instability disclosure.

**Why Frontiers in Pharmacology.** The work sits at the junction of clinical pharmacology
and clinical decision support. It concerns drug–food and drug–herb interactions in a
chronic ophthalmic therapy, and it evaluates a screening tool the way a pharmacology
audience would want it evaluated: by safety behaviour on real literature cases, by
traceability of every grade, and by explicit limits on what the evidence supports.

**Declarations.** No patient data were used; all items derive from published case reports,
public drug labels and author-written vignettes. The study is not under consideration
elsewhere, and all authors approved the submission. The authors declare no competing
interests. The work received no specific funding.

We hope the manuscript is suitable for review.

Yours sincerely,

Guoqing Wang and Xianglong Yi
Department of Ophthalmology, The First Affiliated Hospital of Xinjiang Medical University,
Urumqi, Xinjiang, China
Correspondence: Xianglong Yi, yixianglong1010@163.com
