Mingmu screens glaucoma food–drug interactions through three layers, each dataset scored for the
claim it can honestly support. Two behaviours matter for safety in principle, refusing out-of-scope queries and staying
silent on negative controls, and neither failed within the evaluated datasets (115 rejection-layer
items, 186 negative controls); both are conformance tests of designed behaviour (§3.2, §3.3),
not evidence of safety in practice, and we do not ask them to carry more weight than that. The 87.6% consistency test is
design conformance: 77.3% on the evidence-anchored subset against 100% on design-only items. Seven
of the 31 external items are published case reports, correct 7/7 at case-level majority (32/35
predictions) with no between-method difference identifiable at n = 7; on the 24 registry-scope
pairs rules are exact by construction, the full system losing one item to an arbiter downgrade.
The external series is no longer claimed to exceed the internal test; that comparison was an
artefact of mixing constructed pairs into the denominator.

**Why the rule layer must own the grading.** The ablation (§3.4): rules alone reach 92.7%
(sensitivity 0.887) against 87.6% (0.811) for the full system, rule+KG is grading-identical
(92.7%), and graph-only retrieval (12.7%) and direct LLM (51.8%) fail. Externally the
arbiter reaches 7/7 against 5/7 on the seven literature cases, unresolvable at n = 7, but costs
one item on the 24 registry-scope pairs (0.875 versus 1.000); retrieval-grounded and direct LLM
grading trail everywhere (0.800 and 0.514; 0.325 and 0.150). A silent LOW on a real interaction is
a potential patient event; only deterministic rules with verified citations are auditable line
by line. The LLM drafts and explains but reviews verdicts only inside a bounded ±1 corridor with
an escalation floor, recording the corridor's two-directional footprint, internal cost and external benefit — forced by data when downgrades of
patient-factor-escalated HIGH verdicts collapsed elderly-subgroup accuracy to 8.9%.

**Failure analysis as a feature.** Table 4 dissects every false negative and false positive with
remediation directions. Knowledge-graph retrieval, claimed since v2.1, was never wired into the
scored pipeline, so no evidence reached the arbiter; v2.4 repaired it (§2.3). Turmeric ×
tacrolimus exposed the class: the evidence sat in registry notes, but no flag-catalogue path
reached the rule engine, so the system answered LOW where literature grades HIGH.

**Limitations.** Eight follow.

(1) *The internal consistency test is not validation*: its reference labels share the rule
engine's origin.

(2) *The external evidence is a seven-case series with a provisional reference.* Only the 7
published case reports of the 31 in-registry items are external evidence, the other 24 being
registry-scope pairs referenced to catalogue severity; at n = 7 no comparative claim is
identifiable (Wilson interval on 7/7: 0.646–1.000). A blinded cross-vendor annotator agreed
exactly on 4/31 and returned UNKNOWN on 24/31; one of the seven is a remediation case, excluded in
sensitivity analysis. **No adjudicated reference standard exists**:
the three-clinician panel gives advice-level agreement only (author-referred,
resident-level raters with three years' clinical experience, no adjudicator), and by plurality the
system would agree on only
1 of the 7 literature items.

(3) *No independent external cohort exists beyond those seven cases.* A search across all 473 rule-firing
combinations found published case reports for seven — a domain-level sparsity; clinical
reliability needs a larger, independently curated set. Feasible routes are prospective
collection, pharmacovigilance disproportionality analyses and expansion into
non-English-language literatures.

(4) *Rule coverage is 5.7% of the registry.* Only 35 of 133 food/herb entries carry a mechanism
flag, so the 16 rules reach 473 of the 8,246 in-registry pairs. Unreached pairs return LOW with
confidence 0 and are **unevaluated, not low-risk**, so the evaluated layers understate the miss
rate that would obtain in clinical use.

(5) *The corpus caps what baselines can do.* The Chinese-language content is bibliographic level
(75 of 225 chunks are title-only records), limiting retrieval-grounded baselines, so comparison
with the rule layer is asymmetric, not superiority.

(6) *Confidence is ceiling-limited, and the recalibration is not deployed.* It spans only
0.000–0.477; its raw ECE of 0.680 is driven by 525 no-signal predictions assigned confidence 0
yet 100% correct (63.0% of the ECE; excluding them, 0.458). The isotonic
fit, a constant-predictor artefact, was retracted; the six-feature logistic recalibration reaches
0.082 but is **not deployed, not on the inference path, and not used in any clinical decision**.

(7) *The arbiter does not earn its place on present evidence.* Its revisions cost 5.1 points
on the internal consistency test, and **all 15 revisions on the 24 catalogue-consistency
pairs were harmful**; it helps on the seven literature cases only at an unresolvable n.
Rule-only is therefore the deployable default, the arbiter optional.

(8) *Only a partial comparison with commercial resources was possible, and it is
uninformative about comparative performance.* We queried Micromedex
2.0 (Merative), *Drug Interactions* module, for all 31 external-validation pairs (accessed 2026-12-08/09).
Nine pairs were answerable by both systems and 3 of those 9 agreed: two identical in
direction and tier, one concordant but graded one tier lower by Micromedex. The remaining 22
are not disagreements but coverage facts, and we report them as such. In fifteen pairs the
drug has no food-interaction dimension at all in Micromedex — clonidine, mannitol and
isosorbide each return zero food-interaction records — so those fifteen pairs are untestable
there by construction. In five pairs the herb or food has no entry in
the interaction lexicon (spinach, kale, danshen, angelica, saffron), and in two pairs no entry could be
resolved at all. Micromedex indexes Western botanicals and not the Chinese diet–therapy
catalogue, so the two systems barely overlap in food space. We quantified that overlap
directly: auditing all 133 catalogue items against the same lexicon, only **7 (5.26%)** have a
standalone entry naming the food itself, a further 26 appear only as a plant part, processed
form or product ingredient, and the remaining 100 are not indexed at all. The 133 × 62 = 8,246 possible
combinations are therefore representable in Micromedex in at most 7 × 62 = 434 cases
(**5.26%**), against 473 reachable by our own rule layer — the two resources occupy largely
different spaces rather than measuring the same one. One methodological point is worth
recording: a two-drug lookup alone returns a false negative for grapefruit–tacrolimus because
no plain grapefruit herb entry exists, whereas the tacrolimus monograph lists the pair as
Major/Good under drug–food, so the drug-level food table must be read as well. A related trap
is that literal string collisions (`kale` returns the antiretroviral Kaletra, `mint` returns
the cough preparation Mintuss) must be excluded rather than counted as coverage. Absence from
Micromedex is treated throughout as a coverage fact and never as a missed interaction.
Lexicomp (Lexidrug) and Natural Medicines remained unaccessed. **This remains a material gap
in establishing comparative clinical value, and we claim no superiority over any mature
resource.**

Four caveats. Robustness spans five deformation types, not exhaustive typo space. The
graph index was built against the pre-v2.3 rule snapshot, not rebuilt; it supplies evidence
text, not grades; the 155/155 identity between rule output and pre-arbiter level shows
staleness cannot alter grading logic. The evaluation used a **single LLM vendor**; because
that gateway was retired, the frozen prediction files, not a live endpoint, are the
reproducibility record; the arbiter's stability across vendors is therefore untested, though
the grading-determining rule layer is vendor-free and deterministic. Patient-factor coverage
depends on complete front-end capture, stated not assumed.

**Deployment and outlook.** The system is for research use only, not cleared for clinical
deployment. Roadmap: catalogue extension for flagged mechanism gaps (starting with
turmeric–tacrolimus), external-series growth toward a powered sample with dual annotation,
confidence reformulation, and panel observations. The four-semantics evaluation geometry is
reusable for LLM-augmented clinical tools.

**Generalizability boundaries.** The scope is narrow: adult Chinese-context patients on
Western-style glaucoma topical therapy, co-exposed to items in a Chinese pharmacopoeia
diet-therapy catalogue. Nothing supports extension to other ethnomedical traditions, non-Chinese
herbal classifications, specific Chinese-market formulations, pediatric or pregnant populations
(only four patient factors are modelled), or non-glaucoma ophthalmic therapy. United States label
logic applied to Chinese prescribing is an undeclared transfer, and patient-facing deployment
depends on the first mile this paper could not close: patients disclosing supplement use to their
ophthalmologist.
