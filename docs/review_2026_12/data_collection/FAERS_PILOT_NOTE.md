# FAERS pilot for the external series — 2026-12-11 (superseded; internal audit record)

## What was run

openFDA `drug/event` endpoint, 2026-12-11. For each of the 31 external in-registry items,
four counts were obtained from `patient.drug.medicinalproduct`:

- reports containing the food/herb term,
- reports containing the drug term,
- reports containing both,
- all reports in the database (`_exists_:receivedate`, 21,054,159).

PRR, ROR and chi-square were computed from the 2×2 table; a pair was labelled a signal if
a ≥ 3, PRR ≥ 2 and chi-square ≥ 4. Terms were the registry's English names (e.g. GINKGO,
WARFARIN, TURMERIC, TACROLIMUS). Raw output:
`faers_pilot_31_2026-12-11.csv`.

## What it showed

- **12 of 31 pairs had no co-reported cases** (a = 0): goji–warfarin, black tea–clonidine,
  black tea–isosorbide, black tea–mannitol, celery–clonidine, celery–mannitol,
  onion–clonidine, onion–mannitol, kale–warfarin, green tea–mannitol, spinach–warfarin,
  and one duplicate.
- Several pairs produced large counts and high PRR, but the pattern is co-reporting rather
  than interaction: turmeric–aspirin a = 3,774 (PRR 7.50), ginger–aspirin a = 514 (PRR 6.51),
  caffeine–clonidine a = 445 (PRR 5.97), caffeine–dorzolamide a = 114 (PRR 6.59),
  garlic–clonidine a = 98 (PRR 5.31), turmeric–tacrolimus a = 95 (PRR 0.87),
  ginkgo–warfarin a = 82 (PRR 2.96).
- The same food/drug pair can appear as a "signal" or not depending on how often both are
  listed as concomitant medications in the same report; FAERS has no food-exposure field and
  no denominator for consumption.

## Why it is not used

1. **It is not an external cohort.** FAERS reports are spontaneous, unadjudicated and
   indication-confounded; a high PRR is a reporting association, not a verified interaction.
   Using it to answer R3-M1 (a larger curated case series) would overclaim.
2. **The food arm is not identifiable.** Herbs and foods appear only when entered as drug
   names; there is no dose, duration or exposure field. The pilot's largest counts are
   driven by co-prescribing (turmeric/ginger with aspirin), which is exactly the confounding
   the manuscript already discusses for spontaneous reporting.
3. **It would add a new analysis, not close a reviewer point.** The reviewer asked for a
   curated external cohort; a disproportionality scan is a different study with its own
   methods, limitations and reporting standard. Bolting it onto this revision would create a
   third evidence layer without adjudication.

The pilot is retained as an audit record of the decision; the 31-pair pilot was superseded by
the 473-pair scan reported in S10 and the response letter.
