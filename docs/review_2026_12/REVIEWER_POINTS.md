# 审稿意见原文存档（2026-12-06 收到）

> 来源：Frontiers in Pharmacology 投稿系统，稿件 10922879（Mingmu）
> 说明：以下为三位审稿人意见的**逐字原文**，不做删改，供整改与回复信引用。
> 编号保持审稿人原编号（第三位审稿人编号跳号，原文如此）。

---

## Reviewer 1 | 27 Nov 2026 | 08:03

While this manuscript addresses a compelling problem in screening Chinese medicinal food-drug interactions via a traceable rule engine and safety-focused evaluation, its methodological rigor and presentation remain somewhat rough and require further refinement as outlined below.

1. Reconsider the framing of "external validation" in the title and abstract, as 24 of the 31 registry entries represent registry-scope pairs benchmarked against internal catalog severity rather than independent ground truth.
2. Specify how reference standards and their uncertainties were constructed in the external registry dataset, aligning reporting with DECIDE-AI requirements rather than deferring reliability caveats to the discussion.
3. Annotate accuracy metrics in Sections 3.7-3.9 and Tables 3 and 5 with "catalogue-derived reference, not externally verified" to prevent misinterpreting internal catalog labels as external validation.
4. Clarify that the Chinese corpus contains only bibliographic metadata, restricting retrieval-grounded baselines compared with the full system's 16-rule engine and 225 curated evidence chunks.
5. Add an explicit fairness caveat in Section 3.8 noting that lower retrieval-baseline accuracy reflects bibliographic corpus constraints rather than methodological inferiority under asymmetric benchmarking conditions.
6. Do not present the 0.082 expected calibration error from six-feature logistic calibration as an operational improvement in summaries, as this model is archived for reporting only rather than deployed.
7. Explain why isotonic calibration was withdrawn due to a constant-predictor artifact and why uncalibrated confidence yielded an expected calibration error of 0.680 from coarse four-level ordinal scores.
8. State clearly in the results and calibration sections that post-hoc confidence calibration was not deployed in production or used in clinical decision-making, preventing reader overinterpretation.
9. Quantify or explicitly describe how decoupling severity grading from retrieval prevents unwired graph or retrieval failures from altering predicted severity grades despite evidence-display impacts.
10. Clarify the exact boundary between the 16-rule grading layer and the 225 curated evidence chunks so readers understand which component governs classification versus provenance.
11. Align broad claims of external generalizability in the abstract and conclusion with the narrower empirical scope shown in the results, ensuring the stated conclusions match the actual data.
12. Ensure all limitation caveats acknowledged in the discussion or limitations section are surfaced directly alongside corresponding tables and result interpretations for transparent evaluation.

---

## Reviewer 2 | 30 Nov 2026 | 03:32

The authors present Mingmu, a rule-based system combining curated pharmacological knowledge, retrieval and bounded LLM arbitration for food-drug interaction screening. The auditable architecture and transparent failure analysis are useful contributions. However, the clinical validity of its rules and safety claims requires substantial revision.

(1) The evidence supporting individual rules needs closer examination. For example, the green-tea transporter rule cites studies of renal protection in mice and cells, which do not directly establish its proposed clinical mechanism or severity. Map each rule to supporting findings, doses and administration routes, and justify extrapolation to glaucoma therapy.

(2) Reference grades remain unresolved: 18/21 clinician judgments on literature items were below the assigned grades. This does not establish which assessment is correct. Independent ophthalmology/pharmacology adjudication with explicit grading criteria is needed before interpreting agreement as clinical accuracy.

(3) The seven published cases provide limited external evidence, and turmeric-tacrolimus informed a subsequent rule addition. Preserve the distinction between repair and independent testing, provide suitable uncertainty intervals, and evaluate a frozen system on untouched cases or restrict the claims accordingly. "Complete safety behaviour" is not supported.

(4) Only 35/133 food/herb entries have mechanism flags. Explain how unflagged in-registry pairs are distinguished from genuinely low-risk combinations. Label-absence controls and deterministic rejection of unregistered entities cannot establish clinical specificity or exclude false reassurance within the registry.

(5) The LLM changes 26/155 grades, including 11 MEDIUM-to-LOW downgrades, despite being described as explanatory rather than decisive. Reconcile this description with the implemented decision pathway and justify downgrade safeguards. Report the circumstances in which arbitration improves or worsens performance relative to rules alone.

(6) Catalogue-derived targets inherently favour methods given those rules, while rejection tests favour the method enforcing the registry gate. Retain these as conformance/component tests, provide matched information and scope constraints for relevant comparisons, and remove unsupported claims of comparative clinical safety.

(7) Reviewer-accessible frozen artefacts are essential given the retired gateway. Provide the evaluated rules, case provenance, prompts, predictions and scoring code, with a clear version manifest. Explain how the older graph index and title-only Chinese records affect the evidence used for arbitration.

(8) Reconcile reporting discrepancies: "one" under-warning among 35 predictions is not 0.086, and Table 4 lists 30 rows whereas the text reports 29 discordant cases. The five uploaded figure numbers also differ from their legends. Verify these against the frozen outputs and provide corrected counts and figure mapping.

Recommendation: Major revision

---

## Reviewer 3（第三位，无编号署名）

The manuscript addresses a clinically relevant topic and presents an interesting approach to screening food-drug interactions in glaucoma pharmacotherapy. The authors are appreciated for transparently reporting the system's limitations and performance discrepancies. However, concerns regarding limited external validation, the lack of an expert-validated reference standard, pharmacological justification of interaction rules and the clinical added value of the LLM component need to be addressed. Broader expert involvement, comparison with established drug information resources and improved methodological transparency would strengthen the study. The authors should also moderate their claims regarding clinical safety, reliability and generalizability. The study has potential, but substantial improvements are required to strengthen its scientific rigor and clinical relevance. Therefore, major revision is recommended.

### Major comments

1. Although the external dataset comprises 31 items, only seven are published case reports, while the remaining 24 are derived from the system's own catalogue. This substantially limits the strength of external validation. A larger, independently curated dataset is necessary to establish clinical reliability.
2. The reference standard remains provisional and has not been independently validated by a multidisciplinary expert panel. The authors should involve clinical pharmacists, ophthalmologists, clinical pharmacologists and drug information specialists to establish consensus-based interaction severity classifications.
3. The turmeric-tacrolimus interaction was used to identify and subsequently correct a deficiency in the rule engine before being included in the final evaluation. This case should be classified as a development or remediation case rather than an independent validation case.
4. Several rules appear to extrapolate general pharmacological mechanisms to specific food-drug combinations without sufficient direct clinical evidence. The authors should critically review the clinical relevance, mechanism, severity and supporting evidence for each interaction rule.
5. The manuscript should clearly differentiate between topical ophthalmic and systemic drug administration. Pharmacokinetic and pharmacodynamic interactions associated with orally administered medications cannot automatically be extrapolated to topical ophthalmic formulations without adequate justification.
6. Some rules, particularly those involving caffeine, alcohol and rapid water consumption, may reflect the physiological effects of dietary intake on intraocular pressure rather than direct food-drug interactions. The authors should clearly distinguish food-drug interactions from food-disease interactions.
7. The criteria used to classify interactions as HIGH, MEDIUM, LOW and UNKNOWN require further clarification. Severity should consider clinical consequences, probability of occurrence, quality of evidence, dose, duration of exposure and patient-specific risk factors. The severity classification should also be differentiated from the strength of supporting evidence.
8. The absence of an interaction in a drug label does not necessarily establish the absence of a clinically significant interaction. Therefore, the reported 100% specificity should be interpreted cautiously and supported by independent expert verification.
9. The reported 100% rejection of out-of-scope queries primarily demonstrates compliance with predefined system rules rather than clinical safety. Expressions such as "complete safety behaviour" and "zero false reassurance" should be restricted to the evaluated datasets and not generalized to clinical practice.
10. The deterministic rule engine demonstrated better internal conformance (92.7% versus 87.6%) and high-risk sensitivity (88.7% versus 81.1%) than the complete system. The authors should provide a stronger justification for allowing the LLM to modify interaction severity, particularly when such modifications may introduce clinically important under-warning.
11. The system includes 133 food/herb entries, but only 35 have mechanism flags. Furthermore, only 16 interaction rules are incorporated. The implications of this limited coverage for missed interactions and clinical applicability should be discussed more critically.
12. The involvement of only three clinicians recruited through author referral limits the reliability and generalizability of the expert assessment. Their professional qualifications, clinical experience, specialties, recruitment process and potential selection bias should be adequately described.
13. The manuscript reports that 18 of 21 clinician judgments were below the literature-derived severity grades. This substantial disagreement raises concerns about the clinical validity of the reference classifications and warrants formal expert adjudication rather than descriptive reporting alone.
17. The study compares Mingmu with direct LLM answering and retrieval-based approaches. Including established drug interaction resources, such as Lexidrug (Lexicomp), Micromedex and Natural Medicines, where relevant interaction coverage is available, would strengthen the clinical relevance of the comparative evaluation.
18. The novelty claim is primarily supported by a narrowly defined PubMed search. The authors should broaden the search strategy to include additional databases, relevant terminology, herbal medicine resources and existing clinical decision support systems before making definitive claims regarding novelty.
19. The absence of a publicly accessible repository and the retirement of the original LLM gateway limit independent reproducibility. The authors should provide accessible source code, rule catalogues, anonymized evaluation datasets, prompts and frozen prediction outputs, subject to applicable licensing restrictions.
20. The system is primarily developed within the Chinese medicinal food context and has not been prospectively evaluated in clinical practice. The title, abstract and conclusions should position Mingmu as a preliminary research prototype rather than an externally validated clinical screening tool.

### Minor comments

1. The title should be revised to reflect the preliminary nature of the study, preferably replacing "safety-focused external validation" with "preliminary safety-focused evaluation."
2. The abstract should clearly distinguish between internal consistency, catalogue conformance and independent external validation.
3. The introduction would benefit from additional relevant literature on food-drug interactions, herb-drug interactions, clinical pharmacy and pharmacovigilance.
4. The authors should clearly define the interaction severity categories and provide a rationale for the patient-specific risk escalation criteria.
8. The expected calibration error (ECE) values reported in the supplementary TRIPOD+AI checklist and the main manuscript should be checked for consistency.
9. The Chinese-language content in the supplementary materials should be translated into English to improve accessibility for international readers.
10. The discussion section is lengthy and repetitive in places. The authors should make it more concise and focus on the key findings and their clinical implications.
12. The references should be checked for completeness, accuracy, consistency and adherence to the journal's formatting guidelines.
13. The authors should clarify the basis for ethical approval exemption and the informed consent procedure followed for the clinician advisory survey.
15. The conclusion should be revised to avoid overstating the clinical safety, reliability and external validity of the proposed system.
