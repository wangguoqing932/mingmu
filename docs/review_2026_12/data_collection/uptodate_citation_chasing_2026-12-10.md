# UpToDate 2018 mirror — citation-chasing log (2026-12-10)

Source: http://167.99.184.127 (UpToDate App Version 2.0, 2018/04, Provided by OpenMed).
Purpose: use topic pages only as a citation index; no UpToDate statement is cited in the manuscript.
Each candidate primary reference was verified in PubMed and Crossref before assessment.

## 1. What the mirror contains

The mirror's topic index (`d/sfiles/dict.js`, 1,157,056 bytes) was downloaded and searched.
Only four herb-specific topics exist:

| Topic | Topic ID | Last updated | Relevant to a Mingmu rule? |
|---|---|---|---|
| Clinical use of ginkgo biloba | 4124 | 2016-10-17 | yes — `ginkgo_anticoag_bleeding` |
| Clinical use of St. John's wort | 4132 | 2017-12-06 | yes — `sjw_cyp3a4_pgp_induction` |
| Apparent mineralocorticoid excess syndromes (including chronic licorice ingestion) | 1116 | 2017-12-12 | yes — `glycyrrhizin_hypokalemia_cai` |
| Clinical use of echinacea / saw palmetto | — | — | no rule; both out of registry |

No dedicated topic exists for turmeric/curcumin, green tea, grapefruit, piperine/black pepper,
tannin, oxalate, tyramine, garlic, ginger, ginseng, goji, danshen or angelica. The general
"Overview of herbal medicine and dietary supplements" (topic 1392) and the caffeine/alcohol/
glaucoma topics were also checked; none contains rule-specific primary data (caffeine topic:
0 mentions of intraocular pressure or glaucoma; glaucoma treatment topic: 0 mentions of caffeine).

## 2. Ginkgo topic (4124)

Relevant statements:
- INTERACTIONS: bleeding risk may increase with NSAIDs and anticoagulants such as heparin or warfarin [68]; reference 68 is a 1998 book (Brinker, Herb Contraindications and Drug Interactions), not a primary study.
- SAFETY: "Combined use of aspirin and ginkgo resulted in spontaneous bleeding into the anterior chamber of the eye [58]." Reference 58 = Rosenblatt M, Mindel J. Spontaneous hyphema associated with ingestion of Ginkgo biloba extract. N Engl J Med 1997;336:1108.
- SAFETY: meta-analysis of 18 RCTs (n=1985) found no significant effect of ginkgo on platelet aggregation, prothrombin time or aPTT [64]. Reference 64 = Kellermann AJ, Kloft C. Pharmacotherapy 2011;31:490.

Assessment: no change. The rule already cites Mai 2025 (2,647 prescriptions; aspirin/clopidogrel
signals; bleeding OR 1.08) and Bone 2008; Mai 2025 is larger and more directly relevant than the
1997 hyphema case. The null coagulation meta-analysis is already reflected in the S2 grade C
("antiplatelet effect is not consistently demonstrated in humans"). Adding either reference
would not change the grade and would re-freeze the rule snapshot without adding evidence.

## 3. St John's wort topic (4132)

Relevant statement: "There was a report of two cases of acute heart transplant rejection from a
reduction in cyclosporine levels due to concomitant St John's wort [11]."
Reference 11 = Ruschitzka F, Meier PJ, Turina M, Lüscher TF, Noll G. Acute heart transplant
rejection due to Saint John's wort. Lancet 2000;355:548-9. DOI 10.1016/S0140-6736(99)05467-7;
PMID 10683008. Verified in PubMed and Crossref (title, journal, volume, pages, authors).

Assessment: no change. The rule already cites Nicolussi 2020 (Br J Pharmacol 177:1212-26;
PMID 31742659), whose abstract explicitly states: "In 2000, a pharmacokinetic interaction
between SJW and cyclosporine caused acute rejection in two heart transplant patients." The
primary case is therefore already represented by the cited review, and adding it would not
change the grade or the rule logic.

## 4. Licorice topic (1116)

Relevant statement: chronic licorice ingestion produces hypertension, hypokalemia, metabolic
alkalosis, low renin and low aldosterone; glycyrrhetinic acid inhibits 11β-HSD2.
Candidate primary reference: Farese RV Jr, Biglieri EG, Shackleton CH, Irony I.
Licorice-induced hypermineralocorticoidism. N Engl J Med 1991;325:1223-7.
DOI 10.1056/nejm199110243251706; PMID 1922210. Verified in PubMed and Crossref.
Other human references in the topic: Sigurjónsdóttir 2001 (dose-response blood pressure),
de Klerk 1997 (hypokalemia and hypertension from licorice chewing gum), Gallacher 2017
(emergency-department presentation).

Assessment: no change. The rule's claim is the additive potassium loss of licorice plus a
carbonic-anhydrase inhibitor; no human study of that combination exists. A licorice-only case
series would support the food arm but not the interaction, would not change grade B, and would
re-freeze the rule snapshot. The S2 card's current wording ("regulatory human evidence") remains
accurate and appropriately modest.

## 5. Broader full-text search (beyond herb-specific topics)

Because topic slugs can hide relevant content, 17 narrative topics were downloaded and searched
in full: complementary/alternative remedies for rheumatic disorders and allergy, herbal
hepatotoxicity, warfarin biology, vitamin K, perioperative anticoagulation and medication
management, alcohol in the perioperative period, open-angle glaucoma (diagnosis and treatment),
infantile glaucoma, and the asthma/cancer CAM reviews. Searches covered all 16 rule foods/herbs
plus the relevant ophthalmic drugs.

Result: the hits were efficacy, toxicity or general CAM discussions, not rule-specific
interaction evidence — turmeric appeared only inside a proprietary arthritis combination;
green tea in allergic conjunctivitis, hepatotoxicity and cancer; ginkgo/SJW/garlic/ginseng in
perioperative discontinuation advice; licorice in an asthma combination. None supplied a primary
study of the interaction claimed by a Mingmu rule. No addition followed from this search.

## 6. Correction found during the broader search (the one real miss)

The turmeric rule's rationale said "PMID 28734960 病例证据", but 28734960 is the Bahramsoltani
2017 *J Ethnopharmacol* review, not a case report. The actual direct evidence is Nayeri 2017,
*Transplant Proc* 49(1):198-200, DOI 10.1016/j.transproceed.2016.11.029, PMID 28104136
(56-year-old liver transplant recipient; tacrolimus 29.9 ng/mL and creatinine 4.2 mg/dL after
recent high-dose dietary turmeric). That case report was not in the rule's citation list, even
though S2 already named it as the development case. In effect the rule cited a review that its
own S2 card says does not cover immunosuppressants, while the primary case was missing.

This was corrected:

- `configs/rules.yaml`: Nayeri 2017 added; rationale PMID corrected from 28734960 to 28104136,
  with the review retained as mechanism.
- `outputs/paper/citation_pool.json`: `POOL-rule-turmeric-case` added (PubMed + Crossref).
- S2, Table 2, Appendix A, Methods, abstract, Figure 1 and legend: 40→41 citations
  (30 formally verified + 11 authoritative); S2 now says "single human case in the exact
  co-medication class, n=1" and keeps the grade-A label as a catalogue attribute with that
  limitation.
- Rule snapshot: delivered hash `aea7e227` (was `e1dc191c`); 31/31 replay identical.
- S9.7/discussion/response letter: "all six warning-level pairs are HIGH" now specifies the
  five-run full-system output; ginkgo–warfarin and grapefruit–tacrolimus are MEDIUM at the rule
  layer and are upgraded by the arbiter.

## 7. Conclusion

- Three herb-specific topics were opened and read; all other rule foods have no topic in this
  2018 mirror. The 17-topic full-text sweep found no additional rule-specific primary evidence.
- Two candidate primary references were verified but not added: Ruschitzka 2000 is already
  covered by the cited Nicolussi 2020 review; Farese 1991 supports the licorice food arm but not
  the licorice–CAI interaction and would not change the grade.
- One real miss was found and fixed: the turmeric rule's direct case report was missing and its
  rationale PMID pointed to the review. The rule now cites Nayeri 2017 directly; the validated
  state is 41 citations, snapshot `aea7e227`, with 31/31 replay unchanged.
