# Supplementary S10. FAERS pharmacovigilance signal scan of the 473 rule-firing pairs

> **Purpose.** A disproportionality scan of the US FDA Adverse Event Reporting System (FAERS) for all 473 rule-firing pairs: a hypothesis-generating signal scan and a second data layer, **not an adjudicated cohort** (FAERS has no food-exposure field, records drugs rather than foods, and a co-report is not an interaction). It does not replace the 31-item external series and does not change any estimate in the paper.

## 1. Data and query

- **Source:** openFDA `drug/event` endpoint, accessed 2026-12-11. Total reports returned: **21,054,159**.
- **Pairs:** the rule engine was run over the 133 food/herb entries × 62 drugs; 473 pairs fired at least one rule (50 HIGH, 259 MEDIUM, 164 LOW by catalogue severity). The 473 comprise 328 food–disease rule pairs and 145 food–drug rule pairs; 151 pairs are covered by food–drug rules, 6 of them jointly with food–disease. Severity is the firing rule's catalogue severity and therefore mixes the two pair types.
- **Counts:** for each pair, four counts were obtained from `patient.drug.medicinalproduct` — reports containing the food/herb term, reports containing the drug term, reports containing both, and all reports.
- **Terms:** the registry's English names were used (for example GINKGO, WARFARIN, TURMERIC, TACROLIMUS). Combination eye products were queried by brand name (GANFORT, COMBIGAN, SIMBRINZA, AZARGA, COSOPT, XALACOM, ROCKLATAN, TAFCOM, DUOTRAV). "Strong tea" was queried as TEA; "alcohol" as ALCOHOL; EPINEPHRINE and UREA include non-ophthalmic products under the same name. These mappings are coarse and are stated as used.
- **Not identifiable:** two foods have no FAERS drug-name equivalent — sugary drink and rapid water loading. Their 82 pairs are not identifiable and are excluded from the correction.
- **Sparse:** 304 pairs had fewer than three co-reports; they are reported, enter the BH correction, and cannot meet the a ≥ 3 signal criterion.
- **Analysis sets:** 87 pairs were evaluable for signal classification; 391 identifiable pairs (87 evaluable + 304 sparse) entered the BH correction; 82 were not identifiable.

## 2. Signal definition

For each of the 391 identifiable pairs the 2×2 table is: a = both terms, b = food only, c = drug only, d = neither. PRR = [a/(a+b)] / [c/(c+d)]; ROR = ad/bc; χ² is the usual four-cell statistic. A Haldane–Anscombe 0.5 correction was applied when any cell was zero. A pair was called a signal if **a ≥ 3, PRR ≥ 2, χ² ≥ 4, and the Benjamini–Hochberg q-value across the 391 identifiable pairs was < 0.05**. The BH denominator is therefore 391 (87 evaluable + 304 sparse), not 87: the sparse pairs cannot be called signals but do count in the correction.

## 3. Disposition

| Disposition | Pairs |
|---|---|
| Rule-firing pairs | 473 |
| Not identifiable in FAERS (sugary drink, water loading) | 82 |
| Sparse (< 3 co-reports) | 304 |
| Evaluable (≥ 3 co-reports) | 87 |
| Signals (a ≥ 3, PRR ≥ 2, χ² ≥ 4, q < 0.05) | 41 |

## 4. High-severity pairs

The 14 evaluable HIGH-severity pairs are listed in full.

| Food/herb | Drug | Co-reports (a) | PRR | BH q | Signal |
|---|---|---|---|---|---|
| danshen | clopidogrel | 3 | 12.17 | 6.6 × 10⁻⁸ | yes |
| goji | aspirin | 6 | 9.17 | 5.2 × 10⁻¹¹ | yes |
| turmeric | aspirin | 3774 | 7.50 | < 10⁻³⁰⁰ | yes |
| ginger | aspirin | 514 | 6.51 | < 10⁻³⁰⁰ | yes |
| danshen | aspirin | 5 | 3.58 | 0.0034 | yes |
| ginger | warfarin | 45 | 2.64 | 2.8 × 10⁻¹¹ | yes |
| turmeric | clopidogrel | 227 | 2.55 | 9.4 × 10⁻⁴⁸ | yes |
| ginger | clopidogrel | 32 | 2.30 | 2.8 × 10⁻⁶ | yes |
| saffron | aspirin | 5 | 2.16 | 0.11 | no |
| turmeric | rivaroxaban | 41 | 1.74 | 6.2 × 10⁻⁴ | no |
| turmeric | warfarin | 171 | 1.57 | 6.8 × 10⁻⁹ | no |
| ginger | rivaroxaban | 5 | 1.36 | 0.56 | no |
| turmeric | tacrolimus | 95 | 0.87 | 0.25 | no |
| turmeric | cyclosporine | 40 | 0.83 | 0.30 | no |

Eight of the 14 HIGH-severity pairs meet the signal definition. The two turmeric rule-catalogue immunosuppressant pairs (turmeric–tacrolimus, turmeric–cyclosporine) show **no** FAERS signal (PRR 0.87 and 0.83).

## 5. Largest signals overall

| Food/herb | Drug | Catalogue severity | Pair type | a | PRR | BH q |
|---|---|---|---|---|---|---|
| caffeine | glycerin | medium | food–disease | 205 | 39.31 | < 10⁻³⁰⁰ |
| caffeine | physostigmine | medium | food–disease | 4 | 35.89 | 1.5 × 10⁻²⁹ |
| alcohol | physostigmine | low | food–disease | 3 | 18.38 | 1.3 × 10⁻¹¹ |
| ginkgo | rivaroxaban | medium | food–drug | 97 | 16.27 | 1.2 × 10⁻³⁰² |
| danshen | clopidogrel | high | food–drug | 3 | 12.17 | 6.6 × 10⁻⁸ |
| caffeine | urea | medium | food–disease | 43 | 11.39 | 1.2 × 10⁻⁸⁸ |
| garlic | brimonidine–timolol | medium | food–drug | 21 | 10.07 | 1.9 × 10⁻³⁸ |
| ginkgo | aspirin | medium | food–drug | 1192 | 9.30 | < 10⁻³⁰⁰ |
| ginkgo | clopidogrel | medium | food–drug | 208 | 9.20 | < 10⁻³⁰⁰ |
| goji | aspirin | high | food–drug | 6 | 9.17 | 5.2 × 10⁻¹¹ |
| turmeric | aspirin | high | food–drug | 3774 | 7.50 | < 10⁻³⁰⁰ |
| alcohol | carteolol | low | food–disease | 9 | 7.03 | 3.1 × 10⁻¹¹ |
| alcohol | clonidine | low | food–disease | 749 | 6.97 | < 10⁻³⁰⁰ |
| alcohol | mannitol | low | food–disease | 75 | 6.94 | 3.3 × 10⁻⁸³ |
| caffeine | dorzolamide | medium | food–disease | 114 | 6.59 | 5.8 × 10⁻¹¹⁸ |

The eight caffeine and alcohol rows are food–disease pairs (the caffeine–IOP and alcohol–IOP rules), not food–drug interactions; they appear here because the scan ranks all rule-firing pairs together.

## 6. Do FAERS signals track catalogue severity?

Among the 87 evaluable pairs, 8 of 14 HIGH-severity pairs and 33 of 73 non-HIGH pairs met the signal definition. The difference is not significant (two-sided Fisher exact **p = 0.56**). This comparison mixes the two pair types (food–disease and food–drug), and severity is the firing rule's catalogue attribute, not a property of the pair type. The largest signals are concentrated in foods and drugs that are commonly co-recorded in the same report (caffeine, alcohol, garlic, ginkgo, ginger, turmeric with aspirin or clopidogrel), a co-reporting pattern that a disproportionality scan cannot read as severity.

## 7. Limitations

1. **No food-exposure field.** Herbs and foods appear only when entered as drug names; there is no dose, duration or dietary exposure. Culinary and supplement use are indistinguishable.
2. **Co-reporting, not interaction.** Aspirin, clopidogrel and warfarin are commonly listed alongside analgesics, supplements and caffeine; a high PRR can reflect co-prescribing, indication or reporting habit.
3. **Duplicates and indication confounding.** FAERS contains duplicate and incomplete reports; no de-duplication or indication adjustment was applied.
4. **Coarse term mapping.** Brand names for combinations and generic names for single agents do not capture every product; TEA, ALCOHOL, EPINEPHRINE and UREA include non-ophthalmic products.
5. **No adjudication.** A signal is not a verified case; the scan cannot serve as an independent cohort.

## 8. Conclusion

The scan yields 41 signals among 87 evaluable pairs of the 473 rule-firing pairs. Signal status is not associated with catalogue severity (p = 0.56), the two turmeric immunosuppressant rule-catalogue pairs show no signal (only turmeric–tacrolimus has a published case), and the largest signals track co-reporting. The scan is exploratory and changes no estimate in the paper.

Data: `faers_scan_473_2026-12-11.csv` (pair-level counts, PRR, ROR, χ², q, signal flag) and `faers_scan_473_2026-12-11.json` (summary and full records).
