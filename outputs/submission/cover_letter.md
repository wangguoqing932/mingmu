# Cover letter

Dear Editor-in-Chief,

We submit the manuscript **"Mingmu: rule-based food–drug interaction screening in glaucoma"** for
consideration as an Original Research in *Frontiers in Pharmacology*.

**What the paper reports.** Patients on lifelong glaucoma pharmacotherapy are routinely exposed to
medicinal foods and herbal supplements, yet no food–drug interaction (FDI) screening tool is
specialised for ophthalmic therapy. Mingmu is a three-layer decision-support system in which a
deterministic, citation-backed rule engine (16 rules; 41 citations: 30 formally verified, 11 authoritative) owns the risk grade,
risk-guided retrieval over a knowledge graph (1,867 nodes / 2,342 edges) supplies traceable
evidence, and a large language model is confined to arbitration within a ±1-grade corridor with an
escalation floor that cannot downgrade a patient-factor-backed HIGH verdict.

**Headline results.** Safety behaviour is categorical: all 115 out-of-scope queries were answered
UNKNOWN (zero false reassurance) and all 186 negative controls stayed silent, versus 48.5% and
90.8% for direct LLM answering. On the seven published case reports of the external series the
system graded 7/7 correctly at case-level majority (32/35 predictions), against 6/7 for graph
retrieval, 4/7 for direct LLM answering and 0/7 for keyword retrieval; on the 24 registry-scope
pairs, which test catalogue consistency rather than external truth, the system scored 23/24 and
the rule layer 24/24 by construction. We state explicitly that seven cases cannot support a
between-method comparative claim, and we claim none. The paper also reports its own failure
record — a retracted calibration attempt, a normalisation security fix, a knowledge-graph
integration repair with a full re-run, and an arbiter-instability disclosure — in full.

**Fit to the journal.** The system operationalises herb–drug interaction knowledge (药食同源
medicinal foods, ophthalmic pharmacotherapy) with a pharmacovigilance-style safety evaluation,
which we believe fits the journal's readership in drug safety, ethnopharmacology and clinical
pharmacology.

**Declarations.** No patient data were used; all evaluation items derive from published case
reports, public drug labels and author-written vignettes (ethics statement in the manuscript).
Author contributions (CRediT), funding, conflict-of-interest and generative-AI statements are in
the manuscript. The manuscript is not under consideration elsewhere, and all authors have
approved the submission.

Sincerely,
Guoqing Wang, on behalf of all authors
Corresponding author: Xianglong Yi (yixianglong1010@163.com)
Department of Ophthalmology, The First Affiliated Hospital of Xinjiang Medical University, Urumqi, China
