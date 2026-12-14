# Supplementary S5. Expanded novelty-search protocol and results

**Date executed**: 2026-12-06 (PubMed, Europe PMC, Crossref) — **Executed by**: the authors (script `scripts/novelty_search.py`, raw output `novelty_search_raw.json`)

> This document replaces the PubMed-only search of the manuscript: the novelty search was expanded to additional databases and additional terms (including herbal-medicine resources and existing clinical decision support systems). The original PubMed-only protocol is retained as S5a.

---

## 1. Why the search was expanded

The novelty claim of the original draft rested on a single PubMed search (three families of search strings, executed on 2026-10-09). The expanded search found that **clinical decision support systems for herb–drug interaction (HDI) have been published** and do not cover ophthalmic routes of administration, so the claim was narrowed (Section 4).

---

## 2. Search strings and hit counts

### 2.1 PubMed (NLM E-utilities), all years, 2026-12-06

| # | Search string | Hits |
|---|---|---|
| P1 | `("food-drug interactions"[tiab] OR "herb-drug interactions"[tiab] OR "food drug interaction"[tiab] OR "dietary supplement-drug"[tiab]) AND (ophthalmic[tiab] OR ophthalmology[tiab] OR glaucoma[tiab] OR "intraocular pressure"[tiab] OR "eye drops"[tiab])` | **0** |
| P2 | `("food-drug interactions"[MeSH] AND glaucoma[MeSH])` | **0** |
| P3 | `("decision support system"[tiab] OR "clinical decision support"[tiab]) AND ("food-drug"[tiab] OR "herb-drug"[tiab] OR "food drug"[tiab]) AND (screening[tiab] OR ophthalm*[tiab])` | **1** |

The single P3 hit: PMID 42536629 (a cross-sectional study of herbal-product use disclosure and database-flagged interactions; not ophthalmology-specialised, and not a screening system).

### 2.2 Europe PMC, 2026-12-06

| # | Search string | Hits |
|---|---|---|
| E1 | `(TITLE_ABS:"food-drug interaction" OR "herb-drug interaction" OR "dietary supplement-drug") AND (TITLE_ABS:ophthalmic OR ophthalmology OR glaucoma OR "intraocular pressure")` | **0** |
| E2 | `(TITLE_ABS:"clinical decision support" OR "decision support system") AND (TITLE_ABS:"food-drug" OR "herb-drug") AND (TITLE_ABS:screening OR ophthalm*)` | **1** |
| E3 | `(TITLE_ABS:"herbal medicine" OR "traditional Chinese medicine") AND TITLE_ABS:glaucoma AND (TITLE_ABS:interaction OR TITLE_ABS:safety)` | **10** |

- The single E2 hit is the same article as the single P3 hit (PMID 42536629).
- All 10 E3 records are studies of the efficacy or mechanisms of traditional Chinese medicine in glaucoma/cataract; none is a screening or grading system for food–drug or herb–drug interactions.

### 2.3 Crossref (citation-level, used to capture conference papers and preprints not indexed by PubMed), 2026-12-06

| # | Search topic | Total returned | Manual assessment |
|---|---|---|---|
| C1 | food drug interaction screening glaucoma ophthalmic decision support | 5,006,253 (broad) | Of the top 8 records, one is an image-based deep-learning glaucoma screening study (fundus photographs); the remainder are screening reviews or programme evaluations, or unrelated records |
| C2 | herb drug interaction clinical decision support system screening | ≈11 million (broad) | Of the top 8 records, **4 are HDI decision support systems**; see the table below |

Crossref's total-results is a fuzzy-match volume under relevance ranking; it served only as a **discovery channel**, and each hit was assessed manually.

---

## 3. Confirmed precedents

| # | Publication | Year | Venue | DOI |
|---|---|---|---|---|
| 1 | Reducing Herb–Drug Interaction Risks: A Clinical Decision Support System for Community Pharmacy (Preprint) | 2023 | JMIR Preprints | 10.2196/preprints.47649 |
| 2 | Herb–Drug Interactions: A Holistic Decision Support System in Healthcare | 2022 | IEEE Healthcom 2022 | 10.1109/healthcom54947.2022.9982729 |
| 3 | Systematic developments of evidence-based Chinese herb–drug interaction monographs for a clinical decision-support database | 2026 | Evidence-Based Chinese Medicine and Technology Assessment | 10.26599/ecmta.2026.9570040 |
| 4 | Evaluation of an optimized context-aware clinical decision support system for drug–drug interaction screening | 2021 | Int J Med Inform | 10.1016/j.ijmedinf.2021.104393 |

**Common boundaries of these systems** (from the item-by-item assessment):

- All target **systemically administered** drugs (community-pharmacy prescription review, inpatient orders, general DDI screening);
- None covers the pharmacokinetic/pharmacodynamic handling of **ophthalmic topical administration** (eye drops);
- None takes as its core methodological claim the **auditable architecture in which the rules hold grading authority and retrieval serves only to supply evidence**;
- None reports a **stratified evaluation of catalogue consistency vs literature-derived evidence**;
- #1/#2 are a preprint and a conference paper from the same research group (Martins et al.); #3 describes the construction methodology of a monograph database.

---

## 4. The narrowed novelty claim (the wording actually adopted in this paper)

**What may be claimed** (supported by the searches):

> Across the three databases above, we **found no** food–drug interaction **screening and grading** decision support system targeting **topical ophthalmic intraocular pressure–lowering drug treatment**.

**What must not be claimed** (already contradicted by the precedents):

- ✗ "No herb–drug interaction decision support system existed previously"
- ✗ "The first system to apply a rule engine + knowledge graph + LLM arbitration to FDI screening" (the novelty of this architectural combination was not systematically searched)
- ✗ "no prior system of this kind"

HDI decision support systems already have precedents (the 4 entries in the table above); what distinguishes this paper from them is the **ophthalmic administration context** and the **evaluation design**, not "being the first to build such a system".

---

## 5. Limitations

1. Crossref is fuzzy-matched and cannot provide reproducible search-string-level counts. CINAHL was not searched (no subscription). Existing tools in the Chinese medicine–food homology field (such as compatibility-review modules built into hospital HIS systems) are mostly unpublished and inaccessible to searching.
2. Of the commercial interaction databases, Micromedex 2.0 (Merative) was queried directly for all 31 items of the external in-registry series (2026-12-08/09); that comparison is reported in §4 limitation (8) and in Supplement S9.
3. The novelty search reflects the literature as of 2026-12-06; the supplementary case-report search ran 2026-12-08 to 12-10.

---

## 6. Search yield for the supplementary case-report search (2026-12-08 to 12-10)

The Chinese-language and additional English-language databases were searched with the pre-specified inclusion and exclusion criteria. The table lists, per database, the query set, records retrieved, records screened and eligible new cases; **a zero is reported as zero**.

| Database | Query set | Records retrieved | Screened | Eligible new cases | Status and note |
|---|---|---|---|---|---|
| PubMed | PM1–PM6 (food/herb × IOP-lowering or registry drug × case reports; strings in `C4_chinese_literature_search.md`) | 490 + 2 + 1,664 + 10 + 11 + ≥50 (overlapping) | PM6 first 14; PM2/PM4/PM5 all | 0 | Run 2026-12-08; PM1/PM3 too broad to screen exhaustively |
| Europe PMC | EP1–EP3 (Chinese + interaction + warfarin/tacrolimus/glaucoma/IOP-lowering drug) | 0 / 0 / 0 | 0 | 0 | Chinese tokenisation limited; a negative result cannot be generalised |
| CNKI | CN1–CN4 (IOP-lowering herb interactions; warfarin–food interaction cases; ginkgo–warfarin bleeding cases; medicine–food interaction) | 1 + 40 + 4 + 1 = 46 | 46 (first page of each) | 0 | Run 2026-12-09 with an author account, no CAPTCHA |
| Wanfang | Same topic strings as CN1–CN4 | 4 + 15 + 2 + 16 = 37 | 37 (all titles/abstracts) | 0 | Run 2026-12-10 with an author session, no CAPTCHA; two candidates excluded (conference abstract; multi-exposure and astragalus has no rule coverage), record in `C4_wanfang_screening_2026-12-10.md` |
| VIP | Same topic strings as CN1–CN4 | 120 + 130 + 247 + 860 = 1,357 | 80 (first page of each) | 0 | Run 2026-12-10 with an author session via Guizhou Provincial Library, no CAPTCHA; three candidates excluded (two-herb exposure with no rule coverage; two intravenous herbal preparations), record in `C4_vip_screening_2026-12-10.md` |
| Embase E1 | Warfarin × (ginkgo/herbal/herb/food/turmeric/ginger/garlic) × (case report/series), title/abstract | 150 (145 articles + 5 trials) | 25 (first page, articles) | 0 | Run 2026-12-10 with institutional access; four food/herb records excluded (persimmon and cannabis outside the 133-item registry; turmeric–warfarin conference abstract without dose; supplement/vitamin K case with no drug exposure) |
| Embase E2 | (cyclosporine/tacrolimus/sirolimus/everolimus) × (St John's wort/Hypericum/turmeric/curcumin/ginger/grapefruit) × (case report/series), title/abstract | 25 (24 articles) | 24 | 1* | Run 2026-12-10; one eligible case identified (St John's wort × cyclosporine, PMID 11684566); see footnote |
| Embase E3 | (ginkgo/garlic/ginger/turmeric/ginseng/green tea) × (aspirin/clopidogrel/prasugrel/ticagrelor/dipyridamole) × (case report/series), title/abstract — **as executed**, covering only two of the six rule-covered circulation-activating herbs (ginger, turmeric) | 8 | 8 | 0 | Run 2026-12-10; ginseng–raltegravir case outside the registry and a ginger–antiplatelet conference abstract without extractable dose/outcome. **Coverage gap:** the six herbs carrying the rule's `circulation_activating_herb` flag are ginger, goji, danggui, saffron, turmeric and danshen; the completed six-herb arm was not executed, so PMID 43058486 (danshen × aspirin) was not retrieved (disclosed in Supplement S3 §2.2) |
| CINAHL | Same topic strings as PubMed | — | — | — | No subscription; not searched |

\* Identified after the 31-item analysis had been frozen. The case has no five-run full-system prediction and is reported in the paper as a rule-layer post hoc check only: the rule `sjw_cyp3a4_pgp_induction` assigns HIGH, concordant with the published loss of cyclosporine activity. It is not included in the 31-item estimates.

**Coverage notes.** The executed E2 string did not include black pepper, long pepper or piperine, so the piperine rule (`piperine_pgp_cyp3a4_inhibition`, HIGH) was not covered by this sweep; the 25-record E2 yield stands as executed. The E3 export was not retained, so the 8-record E3 yield rests on the screening record, with one row (EMB3-06) individually traceable.

**Conclusion**: within the searches that could be executed (PubMed, Europe PMC, CNKI, Wanfang, VIP, Embase), no new case was added to the frozen seven-case series; the external series used for all estimates remains 31 items (7 + 24). Embase identified one further eligible case after the freeze, which is reported only as a rule-layer post hoc check. CINAHL was not searched for lack of subscription, an access limitation rather than a negative result. The Embase E3 arm as executed covered only two of the six rule-covered circulation-activating herbs (ginger, turmeric), so the danshen × aspirin case disclosed in Supplement S3 §2.2 was not retrievable by that arm; this is a coverage gap in the search, not a negative finding.
