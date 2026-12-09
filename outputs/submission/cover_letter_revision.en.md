# Cover letter — revised manuscript

Dear Editor-in-Chief,

Please find enclosed the revised version of our manuscript **"Mingmu: a rule-based food–drug interaction screening prototype for glaucoma pharmacotherapy — a preliminary safety-focused evaluation"** (manuscript 2038256; originally submitted under the title "… an explainable rule-based decision support system … development and safety-focused external validation"). We are grateful to the three reviewers. Their reports converged on one point, which we have accepted in full: the study does not provide external validation. Revising the paper against that point also led us to correct several errors of our own.

**What changed**

1. *Framing.* Mingmu is presented as a research prototype. The 31-item external series is reported as what it is: seven published case reports (a literature-derived case series, the only external evidence) and 24 registry-scope pairs that test catalogue consistency. The rejection layer and the negative controls are described as conformance tests, and the claims in the title, abstract and conclusions were narrowed accordingly.
2. *Errors corrected.* An under-warning count written as "one" (the frozen output has three), a table described as 29 rows (it has 30), a per-run lower bound of 0.807 (0.806), a stale calibration value in the reporting checklist, and a misdescription of the confidence score as a four-level ordinal scale (it is continuous).
3. *New analyses from the frozen outputs.* The net effect of the LLM arbiter is decomposed and found negative on the catalogue pairs (all 15 revisions harmful), so the rule-only configuration is named the deployable default. The calibration error is decomposed, grading is shown to be decoupled from retrieval (155 of 155 predictions), rule coverage is quantified (473 of 8,246 registry pairs), and a sensitivity analysis takes the clinicians' plurality judgement as the reference (agreement on 1 of 7). Small-sample proportions now carry Wilson intervals, and the turmeric case is reported as a remediation case.
4. *Rule-level evidence.* Supplement S2 maps all 16 rules to what their cited sources state on design, species, route and dose; the green-tea rule is graded D.
5. *Materials.* The Supplementary Material (S1–S8) is supplied as one file; a reviewer package with rules, prompts, frozen predictions, scoring code and a manifest of SHA-256 hashes accompanies the submission; a point-by-point response and a file with tracked changes are provided.
6. *References and language.* The reference list is complete and follows the journal's Harvard style; the supplementary content that was in Chinese is supplied in English.

**Ethics.** The clinician survey reported in Section 2.8 was carried out without prior ethical approval. The study has been referred to the Ethics Committee of the First Affiliated Hospital of Xinjiang Medical University, and the committee's determination will be quoted in the Ethics statement once it has been issued. 〔Determination reference to be inserted once issued.〕

**What we have not done**, and say so in the paper rather than around it: the reference standard has not been adjudicated by an independent multidisciplinary panel, no independent external cohort exists beyond the seven published cases, and the comparison with commercial interaction databases remains partial: Micromedex was queried for all 31 pairs, only 9 were answerable by both systems and 3 agreed, and Lexicomp and Natural Medicines remained unlicensed. Each is stated as a limitation with its consequence for the conclusions.

**Declarations.** No patient data were used; all evaluation items derive from published case reports, public drug labels and author-written vignettes. Author contributions (CRediT), funding, conflict-of-interest and generative-AI statements are in the manuscript. The manuscript is not under consideration elsewhere, and all authors have approved this resubmission.

Sincerely,

Guoqing Wang, on behalf of all authors
Corresponding author: Xianglong Yi (yixianglong1010@163.com)
Department of Ophthalmology, The First Affiliated Hospital of Xinjiang Medical University, Ürümqi, China
