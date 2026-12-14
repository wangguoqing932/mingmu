# Embase supplementary search — 2026-12-10

Author session in Microsoft Edge, institutional access to Embase (Elsevier). The Chinese-language
topic strings used for CNKI/Wanfang/VIP return almost nothing in Embase because its indexing is
English; the Embase search therefore used the English strings specified for the PubMed/Embase
strategy (`C4_chinese_literature_search.md`, Section 2), restricted to title/abstract and to case
reports/series to keep the first page screenable.

## Query and yield

```
warfarin:ti,ab AND (ginkgo OR herbal OR herb OR food OR turmeric OR ginger OR garlic):ti,ab
AND ('case report' OR 'case series' OR 'case reports'):ti,ab
```

Embase auto-expanded the terms (`'warfarin'/exp OR 'warfarin'`, etc.). Yield: **150 records**
(145 articles, 5 clinical trials). The 25 article records on the first page were selected and
exported as CSV; all 25 titles and abstracts were screened. No clinical-trial record was a case
report.

| Database | Query set | Records | Screened | Eligible |
|---|---|---|---|---|
| Embase | warfarin × (ginkgo/herbal/herb/food/turmeric/ginger/garlic) × (case report/series), title/abstract | 150 (145 articles + 5 trials) | 25 (first page, articles) | 0 |

The raw 25-record export (Embase CSV, transposed field/value blocks) is archived as
`embase_records_2026-12-10.csv`.

## Records screened (25)

The first page contained: anticoagulant safety/pharmacovigilance analyses (FAERS
disproportionality; DOAC vs warfarin AKI); drug–drug interaction case reports (upadacitinib,
apixaban); warfarin-management or bleeding cases without a food/herb exposure; reviews of
food/herb–anticoagulant interactions; and the food/herb-related records listed below. The
remaining records were not food/herb–drug interaction cases.

## Food/herb-related candidates and disposition

1. **Kim J, Lee S, Moon H, Lee W. Persimmon-induced excessive anticoagulation in a patient with
   mechanical heart valves receiving warfarin therapy: a case report. Medicine (United States)
   2026;105(10):e47861.**  
   51-year-old woman on warfarin after double mechanical valve replacement; daily unripe
   persimmon ("Dangam") for 2 weeks, then elevated PT/aPTT without bleeding; persimmon stopped
   and warfarin reduced, parameters returned to baseline, stable over 3 years.  
   **Excluded:** persimmon (柿子) is not among the 133 registry foods, so the pair is outside the
   in-registry series by construction; it belongs to the out-of-scope/rejection boundary, not to
   the seven-case in-registry positive series. Retained as evidence that food–drug cases exist
   outside the registry.

2. **Stewart D, Lee S, Patel T. Turmeric–warfarin interaction resulting in supratherapeutic INR,
   bleeding, and hospitalization. American Journal of Health-System Pharmacy 2025;82(Suppl
   1):S2697.**  
   54-year-old woman with a mechanical aortic valve on warfarin; INR 8.1 with hematochezia while
   taking an unspecified-dose turmeric capsule; vitamin K reversal and warfarin held.  
   **Excluded:** conference abstract, not a journal article or thesis (same criterion applied to
   the Wanfang conference abstract); turmeric dose not stated. The pair itself is a rule-firing
   positive: it is triggered by the HIGH-severity `antiplatelet_herb_bleeding` rule (turmeric
   carries the antiplatelet-herb flag), and it is excluded only because the conference abstract
   reports no usable dose. Adding it would change the definition of the seven-case series.

3. **Udomuksorn W, et al. Unveiling the impact of water-boiled cannabis on warfarin: a case
   report of atrial fibrillation patients after cannabis legalization in Thailand. Toxicology
   Reports 2024;13:101838.**  
   Three atrial fibrillation patients on warfarin who drank water-boiled cannabis; INR 3.49–4.92
   without bleeding, returning to range after cessation.  
   **Excluded:** cannabis (大麻) is not in the 133 registry, so the cases are outside the
   in-registry series by construction.

4. **Hon ST, et al. Supplement use and acquired vitamin K deficiency bleeding in a child: a case
   report. Malaysian Journal of Pathology 2026;48(1):164-165.**  
   3-year-old boy with vitamin K deficiency bleeding while taking a supplement containing
   probiotics and ginkgo extract; coagulation normalised after vitamin K.  
   **Excluded:** conference abstract; no concomitant drug exposure (the case is supplement-induced
   vitamin K deficiency, not a food/herb–drug interaction); ginkgo is mentioned only in the
   discussion.

5. **Lijun W, et al. Analysis and evaluation on decrease of anticoagulant effect of warfarin by
   herbal and dietary supplements based on case report literature. Adverse Drug Reactions
   Journal 2023;25(9):556-563.**  
   **Excluded:** literature review of 17 previously published case reports, not a primary case.

## Conclusion of the warfarin query (E1)

Embase was searched successfully; 25 first-page records were screened and none met the inclusion
criteria. The search did retrieve food–drug interaction cases, but only for foods outside the
133-item registry (persimmon, cannabis), as a conference abstract without a usable dose
(turmeric–warfarin), or without drug exposure (supplement/vitamin K). All four food/herb records
are retained here for audit.

## 6. Immunosuppressant sweep (E2)

To use Embase beyond the single warfarin string, a second query set targeted the immunosuppressant
rules, where the catalogue contains three high-severity interactions (turmeric, St John's wort and
piperine with calcineurin inhibitors):

```
(cyclosporine OR cyclosporin OR tacrolimus OR sirolimus OR everolimus):ti,ab
AND (St John's wort OR Hypericum OR turmeric OR curcumin OR ginger OR grapefruit):ti,ab
AND ('case report' OR 'case series' OR 'case reports'):ti,ab
```

Yield: **25 records** (24 articles after removing one non-article record). All 24 titles and
abstracts were screened from the exported CSV (archived as
`embase_immunosuppressant_records_2026-12-10.csv`). Records were mostly reviews, pharmacokinetic
studies, and transplant case reports without a food/herb exposure.

**Coverage gap (recorded 2026-12-11).** The executed string above did not include black pepper,
long pepper or piperine. The piperine rule `piperine_pgp_cyp3a4_inhibition` is HIGH
(`entity_b_flags` = `immunosuppressant_context`; `configs/rules.yaml:352-358`) and is reached by
black pepper (`heihujiao`) and long pepper (`bibo`) against cyclosporine or tacrolimus, so this
sweep did not cover one of the three high-severity immunosuppressant interactions. The completed
E2 string below adds the missing terms but was **not executed** in this revision; the 25-record
yield above stands as executed.

Completed E2 string, specified 2026-12-11 and **not executed**:

```
(cyclosporine OR cyclosporin OR tacrolimus OR sirolimus OR everolimus):ti,ab
AND (St John's wort OR Hypericum OR turmeric OR curcumin OR ginger OR grapefruit
     OR 'black pepper' OR 'long pepper' OR piperine):ti,ab
AND ('case report' OR 'case series' OR 'case reports'):ti,ab
```

Food/herb-related records:

1. **Östman V, Hamberg A-K, Yamamoto S, Lorant T. Severe rise in tacrolimus levels following blood
   orange and grapefruit juice intake in a kidney transplant recipient: a case report. Journal of
   Medical Case Reports 2026;20:1:522.**  
   33-year-old male kidney transplant recipient; blood orange juice followed by a supervised
   250 mL grapefruit juice dose; tacrolimus rose sixfold to 30 µg/L with eosinophilic infiltration
   on biopsy. **Not an independent case:** the in-registry pair grapefruit × tacrolimus is reached
   by the shipped rule `green_tea_juice_pgp_oatp` (flag `pgp_oatp_modulating_food` on grapefruit →
   `immunosuppressant_context` on tacrolimus); only the separate grapefruit-specific rule
   `grapefruit_cyp3a4_oral_bb` is restricted to oral beta-blockers. The pair is already in the
   31-item series as PMID 31231823, where that rule fires in five of five runs. Östman 2026 is
   therefore a **second report of an already included grapefruit × tacrolimus pair, not an
   independent case**: the pair is already counted once (PMID 31231823), so this report adds no
   case and leaves the 31-item denominator unchanged. The report itself is not a graded item in
   the series (in the dataset it is encoded as out-of-scope detection, `extval_42706579`, for
   "blood orange juice and grapefruit juice").

2. **Spice-drug interactions: a case report on the use of turmeric, curry and ginger in a renal
   transplant patient on tacrolimus. European Journal of Hospital Pharmacy 2023;31:1:68-69.**  
   **Excluded:** the report describes a negative/absent interaction challenge (tacrolimus levels
   remained stable), not an adverse interaction; no outcome to grade.

3. **Acute Calcineurin Inhibitor Nephrotoxicity Secondary to Turmeric Intake: A Case Report.
   Transplantation Proceedings 2017;49:1:198-200.**  
   **Already in the seven-case series** (PMID 28104136, `extval_28104136`); duplicate, not a new
   case.

4. **Interaction with St. John's wort due to exposure with blackcurrant aroma? How not to present a
   case report of an adverse event. Pharmazie 2019;74:10:595-597.**  
   **Excluded:** methodological commentary on causal attribution, not a primary case report.

5. **Moschella C, Jaber BL. Interaction between cyclosporine and Hypericum perforatum (St. John's
   wort) after organ transplantation. American Journal of Kidney Diseases 2001;38(5):1105-1107.**  
   Kidney transplant recipient who self-initiated St John's wort and developed a marked reduction
   of cyclosporine therapeutic activity. Both entities are in the 133-item registry, and the
   catalogue contains the high-severity rule `sjw_cyp3a4_pgp_induction` (St John's wort ×
   calcineurin inhibitor). **This is a genuinely eligible new case.** It is not among the seven
   literature cases and its pair is not among the 24 registry pairs. rule_llm was replayed on
   2026-12-11 with a live LLM arbiter, but arbitration is not bit-reproducible and the endpoint
   serving that run was not recorded (S7), so a new five-run prediction is not guaranteed
   endpoint-comparable; only the deterministic rule layer was applied (expected: high
   severity, concordant). Whether to
   include it, and in what form, is an author decision because adding it to the external series
   would change the 31-item denominator and every derived external metric. It is recorded here and
   left out of the 31-item series pending that decision.

## 7. Antithrombotic-herb sweep (E3)

A third query set covered herb–antiplatelet/anticoagulant combinations beyond warfarin:

```
(ginkgo OR garlic OR ginger OR turmeric OR ginseng OR 'green tea'):ti,ab
AND (aspirin OR clopidogrel OR prasugrel OR ticagrelor OR dipyridamole):ti,ab
AND ('case report' OR 'case series' OR 'case reports'):ti,ab
```

Yield: **8 records**, all screened on the results page. Records comprised reviews, a ginseng–
raltegravir case report (raltegravir is not in the 133-item registry and no rule covers the pair),
and a conference abstract on ginger with antiplatelet therapy (abstract only, dose and outcome not
extractable). **No eligible new case.**

**Coverage gap (recorded 2026-12-11).** The executed string covered ginkgo, garlic, ginger,
turmeric, ginseng and green tea. Only ginger and turmeric carry the `circulation_activating_herb`
flag that the rule `antiplatelet_herb_bleeding` reads; the six rule-covered herbs are ginger,
goji (枸杞子), danggui (当归), saffron (西红花), turmeric (姜黄) and danshen (丹参)
(`data/seed/entities_a.csv`). The completed six-herb arm — adding goji, danggui, saffron and
danshen — is specified here but was **not executed** in this revision (no Embase access at
revision). Consequence: PMID 43058486 (danshen × aspirin; *BMC Gastroenterol* 2026;26(1):786;
Case Reports; 68-year-old man, duodenal-bulb ulcer bleeding after a danshen extract 20 ml once
daily; route not stated) was not retrieved. It is a published case for
`inscope_ext_danshen_aspirin`, item 3 of the 24 registry-scope pairs, and is disclosed in
Supplement S3 §2.3. The 8-record yield above stands as executed.

**Record-level retention (recorded 2026-12-11).** The E3 export was not retained:
`data_collection/` holds the E1 and E2 exports (`embase_records_2026-12-10.csv`,
`embase_immunosuppressant_records_2026-12-10.csv`) but no E3 export, and
`C4_screening_sheet.csv` records only one E3 row, EMB3-06 (ginseng × raltegravir). The
8 records / 8 screened / 0 eligible yield therefore rests on the session record above, not on a
record-level export; only EMB3-06 is individually traceable.

Completed six-herb arm, specified 2026-12-11 and **not executed** (no Embase access at revision):

```
(ginger OR goji OR 'Lycium barbarum' OR danggui OR 'angelica sinensis'
 OR saffron OR turmeric OR danshen OR 'Salvia miltiorrhiza'):ti,ab
AND (aspirin OR clopidogrel OR prasugrel OR ticagrelor OR dipyridamole):ti,ab
AND ('case report' OR 'case series' OR 'case reports'):ti,ab
```

Re-running it is an author action; the executed 8-record result is not replaced by this
specification.

## 8. Running Embase total

| Query set | Records | Screened | Eligible new cases |
|---|---|---|---|
| E1 warfarin × food/herb | 150 | 25 | 0 |
| E2 immunosuppressants × food/herb | 25 | 24 | 1 (pending author decision) |
| E3 antithrombotic herbs | 8 | 8 | 0 |
| **Total** | **183** | **57** | **1** |

Two further query sets (licorice × diuretic/carbonic-anhydrase inhibitor; green tea × oral
beta-blocker) were drafted but could not be run: the Embase quick-search form stopped accepting
automated text input and returned a "Network Error" on submission in this session. They are noted
here as not executed; no result is claimed for them.
