# Supplementary S5. Expanded novelty-search protocol and results

**Date executed**: 2026-12-06 — **Executed by**: the authors (script `scripts/novelty_search.py`, raw output `novelty_search_raw.json`)

> This document replaces the PubMed-only search of the v2.4 manuscript: before conclusions were drawn, the novelty search was expanded to cover additional databases and additional terms (including herbal-medicine resources and existing clinical decision support systems).

---

## 1. Why the search was expanded

The novelty claim of the original draft rested on a single PubMed search (three families of search strings, executed on 2026-10-09). That search was sufficient to show that there was "no ophthalmology-specialised FDI screening and grading system", but insufficient to support the broader claim that "no such system existed previously". The actual results of the expanded search confirmed this reservation: **clinical decision support systems for herb–drug interaction (HDI) have indeed been published**; they simply do not cover ophthalmic routes of administration. The novelty claim of this paper was therefore narrowed (see Section 4).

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

- The single E2 hit is the same article as the single P3 hit (PMID 42536629), consistent across databases.
- All 10 E3 records were screened by title: all are **studies of the efficacy or mechanisms of traditional Chinese medicine in treating glaucoma/cataract** (systematic reviews, network pharmacology, acupuncture as adjunctive treatment, etc.); **not one of them is a screening/grading system for food–drug or herb–drug interactions**.

### 2.3 Crossref (citation-level, used to capture conference papers and preprints not indexed by PubMed), 2026-12-06

| # | Search topic | Total returned | Manual assessment |
|---|---|---|---|
| C1 | food drug interaction screening glaucoma ophthalmic decision support | ≈63 million (6,300 × 10⁴; broad) | Of the top 8 records, 4 are **image-based glaucoma screening** studies (deep-learning fundus photographs), unrelated to FDI |
| C2 | herb drug interaction clinical decision support system screening | ≈11 million (1,100 × 10⁴; broad) | Of the top 8 records, **4 are HDI decision support systems**; see the table below |

Crossref's total-results is a fuzzy-match volume under relevance ranking and is not specific to the search strings; it therefore served only as a **discovery channel**. Each hit was assessed manually, and these totals are not used as counting evidence.

---

## 3. Confirmed precedents (which must be acknowledged)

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

**It must also be stated explicitly**: HDI decision support systems already have precedents (the 4 entries in the table above); what distinguishes this paper from them is the **ophthalmic administration context** and the **evaluation design**, not "being the first to build such a system".

---

## 5. Limitations

1. Crossref is fuzzy-matched and cannot provide reproducible search-string-level counts; EMBASE and CINAHL were not searched (no subscriptions). CNKI was searched on 2026-12-09 with four topic strings (46 records, first page of each screened) and returned no eligible case report; Wanfang and VIP were not searched (no subscriptions). Existing tools in the Chinese medicine–food homology field (such as compatibility-review modules built into hospital HIS systems) are mostly unpublished and inaccessible to searching.
2. Of the commercial interaction databases, Micromedex 2.0 (Merative) was subsequently queried directly for all 31 external-validation pairs (2026-12-08/09); that comparison is reported in §4 limitation (8) and in supplementary file C5. Lexidrug/Lexicomp and Natural Medicines remained outside the searchable scope and were not compared.
3. The searches reflect the literature as of 2026-12-06 only.
