# Supplementary S2. Rule–evidence map

> **Purpose.** For each of the 16 rules this map gives the mechanism claimed, the direct evidence, the species and administration route of the supporting studies, the dose where a source reports one, ophthalmic applicability, an extrapolation grade and the gap that remains.

> **How the values were obtained (2026-12-08).** Of the 38 cited records, 32 were retrieved and read: 19 as PubMed abstracts, 8 as PubMed Central full texts and 5 as DailyMed label sections. The six passages of the AAO Preferred Practice Pattern are not openly retrievable by machine and are marked *not retrieved*. Section 3 lists, record by record, what each source states; where a source is silent the entry says *not stated*. Nothing is inferred, converted or supplied from memory.

> **Extrapolation grades**
> - **A** — direct clinical evidence in the same route context (ophthalmic or the exact co-medication class)
> - **B** — direct clinical evidence in a different but adjacent route/context
> - **C** — indirect evidence: animal or in-vitro mechanism, or human evidence for a related substrate
> - **D** — mechanistic inference only; no study establishes the claimed interaction in humans

---

## 1. Summary of grades

| Grade | Rules | Count |
|---|---|---|
| A | `vitamin_k_warfarin_surgery`, `antiplatelet_herb_bleeding`, `turmeric_cyp3a4_immunosuppressant` | 3 |
| B | `glycyrrhizin_hypokalemia_cai`, `oxalate_stone_risk_cai`, `grapefruit_cyp3a4_oral_bb`, `sjw_cyp3a4_pgp_induction`, `piperine_pgp_cyp3a4_inhibition` | 5 |
| C | `caffeine_iop_monitoring`, `alcohol_iop_fluctuation`, `water_loading_iop_transient`, `tannin_chelation_oral`, `ginkgo_anticoag_bleeding`, `hypotensive_food_additive` | 6 |
| D | `green_tea_juice_pgp_oatp`, `tyramine_maoi_context` | 2 |

**8 of 16 rules rest wholly or partly on indirect evidence (grades C–D).** The grades are the ones assigned in the shipped catalogue. Where re-reading a cited source showed that the source supports less than the card first stated, this is recorded under *Evidence check* on the card; the grades themselves were not changed here.

---

## 2. Per-rule map

| rule_id | Interaction class | Mechanism claimed | Direct evidence | Species and route | Dose | Ophthalmic applicability | Evidence directness | Extrapolation grade | Gap |
|---|---|---|---|---|---|---|---|---|---|
| ``caffeine_iop_monitoring`` | food–disease (IOP) | Transient caffeine-induced IOP rise may disturb monitoring of IOP-lowering efficacy | AAO PPP POAG 2026 (p. 57); Yoon 2019 *Surv Ophthalmol*; Yan 2024 *Turk J Ophthalmol*; Perez 2019 *Curr Opin Ophthalmol* | Human; dietary oral (coffee, strong tea) | About 4 mg/kg/day habitual intake (≈3 cups of coffee for 70 kg); transient IOP rises after >180 mg (Yan 2024). Not modelled | Direct on the IOP endpoint; no drug-level interaction is claimed | indirect (evidence is for the food–IOP effect, not an interaction with the drug) | C | Acts on the disease endpoint, not on the drug; classified as food–disease |
| ``alcohol_iop_fluctuation`` | food–disease (IOP) | Ethanol causes bidirectional IOP fluctuation, disturbing stable assessment of efficacy | AAO PPP 2026 (p. 17); Stuart 2022 *Ophthalmology* systematic review and meta-analysis | Human; dietary oral | By grams of alcohol: <10 g no significant change; 10–30 g lowers IOP by 1–4 mmHg; about 40 g by up to 6 mmHg (Stuart 2022). Not modelled | Direct on the IOP endpoint | indirect (evidence is for the food–IOP effect, not the drug) | C | Classified as food–disease; no drug-level PD interaction claimed |
| ``water_loading_iop_transient`` | food–disease (IOP) | Rapid high-volume intake transiently raises aqueous production and IOP (water-loading test principle) | AAO PPP 2026 (pp. 7, 11, 12, 35) | Human; dietary oral | AAO PPP only; text not machine-retrievable, so no volume was extracted. Not modelled | Direct on the IOP endpoint | indirect (evidence is for the physiological IOP effect, not the drug) | C | Classified as food–disease; a physiological pressor effect, not an interaction with the drug |
| ``glycyrrhizin_hypokalemia_cai`` | food–drug | Glycyrrhizin inhibits 11β-HSD2 → apparent mineralocorticoid excess, additive potassium loss with a carbonic-anhydrase inhibitor | FDA DailyMed acetazolamide SPL (warnings: hypokalemia/electrolyte); methazolamide SPL | Human; regulatory labelling; the systemic (oral/IV) CAI route carries the warning | Drug side: acetazolamide 250 mg–1 g per 24 h; methazolamide 50–100 mg two or three times daily (labels). Liquorice dose not stated. Not modelled | Partial by route: the warning attaches to systemic CAIs; topical CAIs have far lower systemic exposure | indirect (each potassium-losing arm is documented separately; the combination is not studied) | B | Oral and topical CAIs are not graded separately |
| ``oxalate_stone_risk_cai`` | food–drug | CAIs raise urinary calcium and lower urinary citrate → calcium-oxalate stone risk; high-oxalate diet is additive | Au 2016 *J Neuro-Ophthalmol*: a registry-based **case–control study** of acetazolamide-treated idiopathic intracranial hypertension (19 stone cases, 40 controls); acetazolamide SPL, which lists renal stones among adverse reactions | Human; case series of **oral** acetazolamide | Acetazolamide label 250 mg–1 g per 24 h; in Au 2016 daily dose was unrelated to stone formation (OR 0.95, 95% CI 0.86–1.05). Not modelled | Systemic CAIs; topical CAI exposure is much lower | direct for CAI-induced nephrolithiasis in humans, indirect for the dietary contribution | B | Route-dependent; systemic and topical CAIs are not separated |
| ``vitamin_k_warfarin_surgery`` | food–drug | Dietary vitamin K antagonises warfarin (an NTI drug), destabilising anticoagulation | Coumadin SPL (dietary vitamin K section); Tan 2020 *Br J Clin Pharmacol* systematic review; Chua 2015 *Singapore Med J* | Human; oral warfarin with dietary intake — the exact route context | Warfarin dose individualised to INR (target 2.5; range 2.0–3.0); increased vitamin K intake lowers INR response; no dietary threshold (label). Not modelled | Comorbidity anticoagulant in an ophthalmic surgical context | direct (label counselling and a systematic review address dietary vitamin K with warfarin) | A | None material for the mechanism; dose unmodelled |
| ``antiplatelet_herb_bleeding`` | food–drug | Circulation-activating herbs add antiplatelet effect to antithrombotic drugs | Tan 2020 systematic review; Rivera 2012 *Pharmacotherapy* (probable goji–warfarin interaction) | Human; oral antithrombotics with dietary or herbal intake | Goji juice for 4 days before admission, quantity not stated (case report); no dose in the review. Not modelled | Comorbidity antithrombotic context; bleeding risk relevant to ophthalmic surgery | direct at case level for goji, indirect for the other herbs in the flag set | A | Class-level extrapolation: herb-specific evidence exists mainly for goji |
| ``hypotensive_food_additive`` | food–drug | Blood-pressure-lowering foods add to the systemic hypotensive effect of systemically absorbed IOP-lowering drugs | Ried 2016 *J Nutr* (garlic RCT); Ried 2012 *Eur J Clin Nutr* (aged garlic dose–response RCT) | Human RCTs; oral garlic supplementation | Aged garlic extract 240, 480 or 960 mg/day for 12 weeks; 480 mg/day lowered systolic BP by 11.8 mmHg vs placebo (RCT). Not modelled | The drug arm (topical β-blocker with systemic absorption) is ophthalmic; the food arm is oral | indirect (garlic's blood-pressure effect is established; the combination is not measured) | C | The combination with topical β-blockers is unmeasured |
| ``grapefruit_cyp3a4_oral_bb`` | food–drug | Furanocoumarins inhibit intestinal CYP3A4, raising exposure of oral CYP3A4 substrates | Seden 2010 *Drugs*; Bailey 1998 *Br J Clin Pharmacol*; Kane 2000 *Mayo Clin Proc* | Human; requires oral administration — the mechanism is intestinal | No numerical amount in any cited source; effect depends on furanocoumarin content and volume of juice. Not modelled | **Dormant for topical β-blockers by design**: the drug flag is `oral_beta_blocker`, which no registry entry carries | direct (human pharmacokinetic studies in the oral route) | B | **Oral-to-topical extrapolation would be a genuine error here, and the system does not perform it.** The mechanism is intestinal, the rule requires an oral β-blocker, none is registered, and the rule reaches 0 pairs |
| ``green_tea_juice_pgp_oatp`` | food–drug | Green-tea catechins modulate P-gp/OATP, potentially altering narrow-therapeutic-index immunosuppressant exposure | Back 2015 *Transplant Proc* (**mice**); Hisamura 2006 *Basic Clin Pharmacol Toxicol* (**cell culture**) | Mouse (n = 20): extract 100 mg/kg by **subcutaneous** injection; LLC-PK1 cell culture. No oral human exposure studied | Mice: tacrolimus 1 mg/kg IP, extract 100 mg/kg SC; cells: FK506 50 µM, extract 6.25–25 µg/ml. No human dose | Comorbidity immunosuppressant only; no ophthalmic route or drug | indirect (murine/cell) | D | **The rule's claim is not supported by its citations.** Neither study addresses P-gp or OATP, both report a *protective* direction (green tea reduces tacrolimus nephrotoxicity or cytotoxicity), and the animal dose was not oral. The severity basis is restated as general transporter modulation in a narrow-therapeutic-index immunosuppressant context; the rule reaches 6 in-registry pairs and fired on one of the 31 external items (grapefruit–tacrolimus, PMID 31231823, in all five runs, at its design severity MEDIUM), which the arbiter raised to HIGH |
| ``turmeric_cyp3a4_immunosuppressant`` | food–drug | Curcuminoids inhibit CYP3A4, raising exposure of CYP3A4-metabolised immunosuppressants | Bahramsoltani 2017 *J Ethnopharmacol* (review of pharmacokinetic interactions with conventional drugs) | Human pharmacokinetic literature; oral curcumin with oral immunosuppressant | No dose stated in the cited review's abstract. Not modelled | Comorbidity immunosuppressant context | direct (human pharmacokinetic review plus case-level evidence) | A | Development case (turmeric × tacrolimus), not independent evidence |
| ``tyramine_maoi_context`` | food–drug | Tyramine-rich foods can precipitate hypertensive crisis in patients on MAO inhibitors | Brown 1989 *J Clin Pharmacol*; Gillman 2017 *CNS Spectr*; Horwitz 1964 *JAMA* | Human; oral MAOI with dietary tyramine | No numerical dose; recommendations rest on the amine content of foods. Two of three records have no abstract. Not modelled | **No MAOI is in the registry**, so the rule cannot fire | direct for the MAOI–tyramine interaction in humans, but unreachable in this system | D in this system | Dormant defensive rule; the grade reflects reachability, not evidence quality |
| ``tannin_chelation_oral`` | food–drug | Tannins and polyphenols chelate oral drugs, reducing bioavailability | Acetazolamide SPL (oral administration counselling); Teng 2019 *Crit Rev Food Sci Nutr* | Human; **requires oral drug administration** | Drug side: acetazolamide 250 mg–1 g per 24 h (label). Tea or tannin dose not stated. Not modelled | Gated on `oral_absorption_sensitive`, which only oral CAIs carry; topical drops are unaffected | indirect (general polyphenol–bioavailability evidence, not for the specific pairs) | C | Magnitude in a given patient is unknown |
| ``sjw_cyp3a4_pgp_induction`` | food–drug | Hyperforin strongly induces CYP3A4 and P-gp, lowering immunosuppressant concentrations | Nicolussi 2020 *Br J Pharmacol*; Soleymani 2017 *Expert Opin Drug Metab Toxicol* | Human; oral St John's wort with oral immunosuppressants | No clinically relevant interaction up to 1 mg hyperforin per day in transplant patients (Nicolussi 2020). Not modelled | Comorbidity immunosuppressant context | direct (clinical interaction evidence reviewed for CYP3A4/P-gp induction) | B | Onset and offset of induction are not modelled |
| ``ginkgo_anticoag_bleeding`` | food–drug | Ginkgo leaf antiplatelet activity is additive with antithrombotic drugs | Mai 2025 *PLOS ONE* (bleeding-risk and coagulation-profile analysis); Bone 2008 *Mol Nutr Food Res* | Human, but the effect is inconsistent across trials; oral ginkgo | No dose reported in either source. Not modelled | Comorbidity antithrombotic context | indirect to conflicting (human trials do not consistently show a coagulation effect) | C | Antiplatelet effect is not consistently demonstrated in humans |
| ``piperine_pgp_cyp3a4_inhibition`` | food–drug | Piperine inhibits CYP3A4 and P-gp, raising exposure of NTI CYP3A4 substrates | Bhardwaj 2002 *JPET* (piperine inhibits human P-gp and CYP3A4); Lin 2024 *Int J Mol Sci* (PBPK prediction) | Human enzyme and cell systems plus PBPK modelling; oral pepper/piperine with oral substrate | PBPK simulation: piperine 20 mg/day for 7 days; in-vitro IC50 15.5 µM and 74.1 µM. Not modelled | Comorbidity immunosuppressant context | mechanistic (in-vitro human systems and model-based prediction, no clinical outcome study) | B | No clinical case series establishes the magnitude |

Column 6 is a summary; the verbatim statement of each source is in Section 3.

### `caffeine_iop_monitoring` — MEDIUM · grade C · interaction class: **food–disease (IOP)**

| Field | Content |
|---|---|
| Mechanism claimed | Caffeine produces a transient intraocular-pressure rise that may interfere with monitoring of IOP-lowering efficacy |
| Direct evidence | AAO Preferred Practice Pattern (POAG 2026, p.57, lifestyle counselling); Yoon 2019 *Surv Ophthalmol* review; Yan 2024 *Turk J Ophthalmol* review; Perez 2019 *Curr Opin Ophthalmol* |
| Species / route | Human; **dietary oral** intake (coffee, strong tea); one trial cited by Yan 2024 used topical 1% caffeine eye drops. Not an ophthalmic-route interaction |
| Dose | Yan 2024 gives habitual intake as about 4 mg/kg body weight per day (roughly three cups of coffee for a 70-kg adult) and reports transient IOP elevations after more than 180 mg of caffeine, judged unlikely to affect glaucoma progression; routine caffeine cessation is not recommended. Yoon 2019 and Perez 2019 state no amount; the AAO PPP page is not machine-retrievable. **No dose threshold is modelled** |
| Ophthalmic applicability | Direct: the outcome of interest is IOP, which is the treated parameter |
| Extrapolation grade | **C** — human evidence, but the effect is on IOP physiology, not on the drug |
| Gap | This is a **food–disease** rule, not a food–drug interaction: caffeine acts on the disease endpoint, not on the pharmacokinetics or pharmacodynamics of the drop. The paper now classifies it as such |
| Evidence check (source re-read 2026-12-08) | Yan 2024 calls the IOP rise statistically significant but clinically insignificant, and Perez 2019 reports moderate intake of tea and coffee as *possibly protective* against glaucoma. The cited sources support a monitoring recommendation; none reports a clinically significant IOP rise from habitual intake. |

### `alcohol_iop_fluctuation` — LOW · grade C · **food–disease (IOP)**

| Field | Content |
|---|---|
| Mechanism claimed | Ethanol causes bidirectional IOP fluctuation, disturbing stable assessment of IOP-lowering efficacy |
| Direct evidence | AAO PPP 2026 (p.17); Stuart 2022 *Ophthalmology* systematic review and meta-analysis |
| Species / route | Human; dietary oral |
| Dose | Stuart 2022 reports acute effects by dose: a non-significant IOP reduction below 10 g, reductions of 1 to 4 mmHg at 10 to 30 g and up to 6 mmHg approaching 40 g; no dose–response meta-analysis was performed. The AAO PPP page is not machine-retrievable. **No dose threshold is modelled** |
| Ophthalmic applicability | Direct on the IOP endpoint |
| Extrapolation grade | **C** — human epidemiological evidence about IOP, not about the drug |
| Gap | **food–disease**, not food–drug. The three-clinician panel unanimously advised AVOID for both alcohol items graded LOW, a challenge to the severity assignment now reported as input to catalogue review |

### `water_loading_iop_transient` — LOW · grade C · **food–disease (IOP)**

| Field | Content |
|---|---|
| Mechanism claimed | Rapid high-volume water intake transiently increases aqueous production and raises IOP (the water-loading test principle) |
| Direct evidence | AAO PPP 2026 (pp. 7, 11, 12, 35) |
| Species / route | Human; dietary oral |
| Dose | The only citations are four AAO PPP passages, whose text could not be retrieved by machine for this map; no volume is extracted here. The water-loading provocation uses a defined volume in the literature; **the system models no volume** |
| Ophthalmic applicability | Direct on the IOP endpoint |
| Extrapolation grade | **C** — human physiological evidence about IOP |
| Gap | **food–disease**. A clinician respondent noted the mechanism is a physiological pressor effect, not an interaction with the drug; the classification now reflects this |

### `glycyrrhizin_hypokalemia_cai` — HIGH · grade B

| Field | Content |
|---|---|
| Mechanism claimed | Glycyrrhizin inhibits 11β-HSD2 → apparent mineralocorticoid excess → potassium loss, additive with carbonic-anhydrase-inhibitor potassium loss |
| Direct evidence | FDA DailyMed acetazolamide SPL (warnings: hypokalemia/electrolyte); methazolamide SPL |
| Species / route | Human; regulatory labelling. The CAI arm includes **both oral/IV and topical** agents, but the hypokalemia warning attaches to systemic CAIs |
| Dose | The labels give the drug doses (acetazolamide 250 mg to 1 g per 24 hours for glaucoma; methazolamide 50 to 100 mg two or three times daily) and no glycyrrhizin or liquorice amount. **No dose threshold is modelled** |
| Ophthalmic applicability | **Partial by route.** Systemic CAIs (acetazolamide, methazolamide) carry the electrolyte warning; topical CAIs (dorzolamide, brinzolamide) have far lower systemic exposure. The rule fires on the CAI class as encoded, and escalation to HIGH is triggered by renal impairment |
| Extrapolation grade | **B** — regulatory human evidence, adjacent route context |
| Gap | The route distinction between oral and topical CAIs is not separately graded; this is a real limitation for topical-only patients |

### `oxalate_stone_risk_cai` — MEDIUM · grade B

| Field | Content |
|---|---|
| Mechanism claimed | CAIs raise urinary calcium and lower urinary citrate → calcium-oxalate stone risk; high-oxalate diet is additive |
| Direct evidence | Au 2016 *J Neuro-Ophthalmol*: a registry-based **case–control study** of acetazolamide-treated idiopathic intracranial hypertension (19 stone cases, 40 controls); acetazolamide SPL, which lists renal stones among adverse reactions |
| Species / route | Human; the case series concerns **oral** acetazolamide |
| Dose | Mean daily acetazolamide dose was analysed as a continuous variable and was **not** related to stone formation (OR 0.95, 95% CI 0.86–1.05); the abstract states no route. The label gives 250 mg to 1 g per 24 hours for glaucoma. **No dose threshold is modelled** |
| Ophthalmic applicability | Applies to systemic CAIs; the topical CAI exposure is much lower |
| Extrapolation grade | **B** |
| Gap | As above: route-dependent, and the rule does not distinguish systemic from topical CAI |
| Evidence check (source re-read 2026-12-08) | An earlier description called Au 2016 a case series that reported doses; it is a case–control study and found no dose relationship. The additive-risk claim therefore rests on the label warning, not on a dose–response. |

### `vitamin_k_warfarin_surgery` — HIGH · grade A

| Field | Content |
|---|---|
| Mechanism claimed | Dietary vitamin K antagonises warfarin (an NTI drug), destabilising anticoagulation; in the peri-surgical ophthalmic context INR fluctuation is a bidirectional bleeding/thrombosis risk |
| Direct evidence | Coumadin SPL (dietary vitamin K section); Tan 2020 *Br J Clin Pharmacol* systematic review; Chua 2015 *Singapore Med J* (warfarin × Chinese herbal medicines) |
| Species / route | Human; **oral** warfarin with dietary intake — the exact route context |
| Dose | The label individualises the warfarin dose to INR (target 2.5, range 2.0–3.0 for venous thromboembolism), lists increased vitamin K intake as a factor that lowers INR response and states no dietary threshold. **No dose threshold is modelled** |
| Ophthalmic applicability | The co-medication (warfarin) is systemic but is in the ophthalmic registry as a comorbidity drug; the surgical context is ophthalmic |
| Extrapolation grade | **A** — direct, same route, regulatory plus systematic-review support |
| Gap | None material for the mechanism; dose remains unmodelled |
| Evidence check (source re-read 2026-12-08) | The advice to keep vitamin K intake consistent, quoted in an earlier version of this card, is not in the retrieved label sections; the label's statement is that increased vitamin K intake lowers INR response. |

### `antiplatelet_herb_bleeding` — HIGH · grade A

| Field | Content |
|---|---|
| Mechanism claimed | Circulation-activating herbs add antiplatelet effect to antithrombotic drugs |
| Direct evidence | Tan 2020 systematic review; Rivera 2012 *Pharmacotherapy* (probable goji–warfarin interaction, a case report) |
| Species / route | Human; oral antithrombotics with dietary/herbal intake |
| Dose | The case report gives duration only (goji juice for four days before admission; quantity not stated) and the systematic review states no dose. **No dose threshold is modelled** |
| Ophthalmic applicability | Comorbidity antithrombotic context; the bleeding risk is relevant to ophthalmic surgery |
| Extrapolation grade | **A** — direct human case-level and systematic-review evidence |
| Gap | Herb-specific evidence exists for goji but not for every herb in the flag set (danshen, ginger, turmeric, saffron share the flag). This is a **class-level extrapolation within grade A** and should be read as such |

### `hypotensive_food_additive` — MEDIUM · grade C

| Field | Content |
|---|---|
| Mechanism claimed | Blood-pressure-lowering foods (garlic, celery, onion) add to the systemic hypotensive effect of IOP-lowering drugs that have systemic absorption |
| Direct evidence | Ried 2016 *J Nutr* (garlic RCT); Ried 2012 *Eur J Clin Nutr* (aged garlic dose–response RCT) |
| Species / route | Human RCTs; **oral** garlic supplementation |
| Dose | Ried 2012: 240, 480 or 960 mg aged garlic extract daily for 12 weeks (0.6, 1.2 or 2.4 mg S-allylcysteine); 480 mg per day was the lowest dose with a significant effect (systolic BP −11.8 ± 5.4 mmHg versus placebo). Ried 2016 gives no dose in its abstract. **No dose threshold is modelled** |
| Ophthalmic applicability | The drug arm (topical β-blocker with systemic absorption) is ophthalmic; the food arm is oral |
| Extrapolation grade | **C** — the RCTs establish garlic's blood-pressure effect, not an interaction with topical β-blockers |
| Gap | No study measures the combination. The inference is that systemic absorption of topical β-blockers plus a hypotensive food could be additive — plausible, unmeasured |

### `grapefruit_cyp3a4_oral_bb` — MEDIUM · grade B · **route-gated**

| Field | Content |
|---|---|
| Mechanism claimed | Furanocoumarins in grapefruit inhibit intestinal CYP3A4, raising exposure of oral CYP3A4 substrates |
| Direct evidence | Seden 2010 *Drugs*; Bailey 1998 *Br J Clin Pharmacol*; Kane 2000 *Mayo Clin Proc* |
| Species / route | Human; the mechanism is **specifically intestinal/oral** — it requires oral administration |
| Dose | None of the three cited sources gives a numerical amount; the effect is described as depending on furanocoumarin and flavonoid concentrations and on the volume of juice consumed. **No dose threshold is modelled** |
| Ophthalmic applicability | **This rule is dormant for topical β-blockers by design.** Its drug flag is `oral_beta_blocker`; the ophthalmic registry's β-blockers carry `beta_blocker_topical_systemic_absorption`, which does not match. No oral β-blocker is in the registry |
| Extrapolation grade | **B** — strong human evidence, but the rule cannot fire on the registry as shipped |
| Gap | **Oral-to-topical extrapolation would be a genuine error here, and the system does not perform it.** The mechanism is intestinal, the rule requires an oral β-blocker, none is registered, and the rule reaches 0 pairs |

### `green_tea_juice_pgp_oatp` — MEDIUM · grade D · **explicitly downgraded**

| Field | Content |
|---|---|
| Mechanism claimed | Green-tea catechins modulate P-gp/OATP, potentially altering exposure of narrow-therapeutic-index immunosuppressants |
| Direct evidence | Back 2015 *Transplant Proc* — "Antiproteinuric Effects of Green Tea Extract on Tacrolimus-Induced Nephrotoxicity in **Mice**"; Hisamura 2006 *Basic Clin Pharmacol Toxicol* — "Protective Effect of Green Tea Extract and Tea Polyphenols against FK506-Induced Cytotoxicity" (**cell culture**) |
| Species / route | **Murine and in-vitro.** Mice (n = 20; four groups of five) received tacrolimus 1 mg/kg intraperitoneally and green tea extract 100 mg/kg by **subcutaneous** injection — not as juice or an oral dose; the second study added extract to LLC-PK1 kidney-cell cultures. Neither measures human transporter kinetics |
| Dose | Animal: tacrolimus 1 mg/kg IP, green tea extract 100 mg/kg SC. Cell culture: FK506 50 µM (41.1 µg/ml) with extract 6.25, 12.5 and 25 µg/ml. **No human dose or route** |
| Ophthalmic applicability | The drug arm (tacrolimus, cyclosporine) is a comorbidity immunosuppressant, not an ophthalmic drug |
| Extrapolation grade | **D — mechanistic inference only** |
| Gap | **The rule's claim is not supported by its citations.** Neither study addresses P-gp or OATP, both report a *protective* direction (green tea reduces tacrolimus nephrotoxicity or cytotoxicity), and the animal dose was not oral. The severity basis is restated as general transporter modulation in a narrow-therapeutic-index immunosuppressant context; the rule reaches 6 in-registry pairs and fired on one of the 31 external items (grapefruit–tacrolimus, PMID 31231823, in all five runs, at its design severity MEDIUM), which the arbiter raised to HIGH |

### `turmeric_cyp3a4_immunosuppressant` — HIGH · grade A

| Field | Content |
|---|---|
| Mechanism claimed | Curcuminoids inhibit CYP3A4, raising exposure of CYP3A4-metabolised immunosuppressants |
| Direct evidence | Bahramsoltani 2017 *J Ethnopharmacol* — pharmacokinetic interactions of curcuminoids with conventional drugs (review) |
| Species / route | Human pharmacokinetic literature; oral curcumin, oral immunosuppressant |
| Dose | The cited review states no dose in its abstract. **No dose threshold is modelled** |
| Ophthalmic applicability | Comorbidity immunosuppressant context |
| Extrapolation grade | **A** — human PK evidence for the exact substrate class |
| Gap | **This rule was added in response to the turmeric × tacrolimus case report (PMID 28104136).** That case is therefore a development case, not independent validation; the paper labels it so and reports the sensitivity analysis excluding it |
| Evidence check (source re-read 2026-12-08) | The review's abstract names cardiovascular drugs, antidepressants, anticoagulants, antibiotics, chemotherapeutic agents and antihistamines as the concomitant drugs studied — immunosuppressants are not among them — and states that only one clinical trial proved a significant alteration, indicating the need for further human studies. **The grade-A label assigned in the shipped catalogue is not supported by this source; the grade is retained as a catalogue attribute and the limitation is stated here.** |

### `tyramine_maoi_context` — MEDIUM · grade D · **dormant**

| Field | Content |
|---|---|
| Mechanism claimed | Tyramine-rich foods can precipitate hypertensive crisis in patients on MAO inhibitors |
| Direct evidence | Brown 1989 *J Clin Pharmacol*; Gillman 2017 *CNS Spectr*; Horwitz 1964 *JAMA* |
| Species / route | Human; oral MAOI and dietary tyramine — a well-established, classic interaction |
| Dose | Brown 1989 gives no numerical dose (recommendations rest on the amine content of foods); the PubMed records for Gillman 2017 and Horwitz 1964 carry no abstract. **No dose threshold is modelled** |
| Ophthalmic applicability | **No MAOI is in the registry**, so the rule cannot fire |
| Extrapolation grade | **D for this system** — the evidence is grade A in the abstract, but the rule is unreachable here |
| Gap | Retained as a dormant defensive rule; reaches 0 pairs. Its grade reflects applicability, not evidence quality |

### `tannin_chelation_oral` — LOW · grade C

| Field | Content |
|---|---|
| Mechanism claimed | Tannins/polyphenols chelate oral drugs, reducing bioavailability |
| Direct evidence | Acetazolamide SPL (oral administration counselling); Teng 2019 *Crit Rev Food Sci Nutr* (polyphenols and bioavailability) |
| Species / route | Human; **requires oral drug administration** |
| Dose | The acetazolamide label gives 250 mg to 1 g per 24 hours and documents one gastrointestinal-absorption interaction, with primidone; it says nothing about tea, tannins or polyphenols. Teng 2019 states no dose. **No dose threshold is modelled** |
| Ophthalmic applicability | Gated on `oral_absorption_sensitive`, which only oral CAIs carry; topical drops are unaffected |
| Extrapolation grade | **C** — the bioavailability effect is established generally, but not for the specific pairs |
| Gap | The magnitude in a given patient is unknown; the advice is timing separation, which is low-risk |
| Evidence check (source re-read 2026-12-08) | Teng 2019 reviews the low oral bioavailability of polyphenols themselves; its abstract does not address chelation of co-administered drugs. The chelation mechanism is therefore not evidenced by the retrieved text of either citation. |

### `sjw_cyp3a4_pgp_induction` — HIGH · grade B

| Field | Content |
|---|---|
| Mechanism claimed | Hyperforin strongly induces CYP3A4 and P-gp, lowering immunosuppressant concentrations → rejection risk |
| Direct evidence | Nicolussi 2020 *Br J Pharmacol*; Soleymani 2017 *Expert Opin Drug Metab Toxicol* |
| Species / route | Human; oral St John's wort with oral immunosuppressants |
| Dose | Nicolussi 2020 states a threshold: no clinically relevant pharmacokinetic interactions with low-hyperforin extracts at up to 1 mg hyperforin per day; Soleymani 2017 gives no dose. **No dose threshold is modelled** |
| Ophthalmic applicability | Comorbidity immunosuppressant context |
| Extrapolation grade | **B** — strong human evidence, but in a transplant rather than ophthalmic population |
| Gap | Onset and offset of induction (weeks) are not modelled, so timing advice is generic |

### `ginkgo_anticoag_bleeding` — MEDIUM · grade C

| Field | Content |
|---|---|
| Mechanism claimed | Ginkgo leaf has antiplatelet activity additive with antithrombotic drugs |
| Direct evidence | Mai 2025 *PLOS ONE* (bleeding-risk and coagulation-profile analysis); Bone 2008 *Mol Nutr Food Res* (evidence review) |
| Species / route | Human evidence is mixed; some trials show no coagulation effect. Oral ginkgo |
| Dose | Neither Mai 2025 (prescription records) nor Bone 2008 reports a ginkgo dose. **No dose threshold is modelled** |
| Ophthalmic applicability | Comorbidity antithrombotic context |
| Extrapolation grade | **C** — the antiplatelet effect is not consistently demonstrated in humans |
| Gap | This rule is the pre-repair majority-level miss on ginkgo × warfarin (PMID 10994537): the rule fires at MEDIUM because the case carries no long-term-anticoagulation factor, while the literature grades the case HIGH. Reported in Table 4 |
| Evidence check (source re-read 2026-12-08) | Bone 2008's abstract states that controlled studies consistently indicate no significant effect on haemostasis; Mai 2025 is a retrospective prescription study (2,647 prescriptions) with a bleeding odds ratio close to the null (1.08, 95% CI 1.04–1.11). |

### `piperine_pgp_cyp3a4_inhibition` — HIGH · grade B

| Field | Content |
|---|---|
| Mechanism claimed | Piperine inhibits CYP3A4 and P-gp, raising exposure of NTI CYP3A4 substrates |
| Direct evidence | Bhardwaj 2002 *JPET* (piperine inhibits human P-gp and CYP3A4); Lin 2024 *Int J Mol Sci* (PBPK prediction for CYP3A4 substrates) |
| Species / route | Human enzyme/cell systems plus PBPK modelling; oral pepper/piperine, oral substrate |
| Dose | Lin 2024 simulates oral piperine 20 mg per day for 7 days; Bhardwaj 2002 gives in-vitro values only (IC50 15.5 µM for digoxin transport and 74.1 µM for cyclosporine transport). **No dose threshold is modelled** |
| Ophthalmic applicability | Comorbidity immunosuppressant context |
| Extrapolation grade | **B** — mechanistic human in-vitro plus model-based prediction, no clinical outcome study |
| Gap | No clinical case series establishes the magnitude. A clinician respondent noted the culinary quantity needed is implausible — a legitimate challenge to real-world relevance, now reported |

---

## 3. What each cited source states

One row per cited record, in the order of Appendix A of the main text. Entries are transcribed from the retrieved text; *not stated* means the retrieved text is silent and *not retrieved* that no text could be obtained.

| Rule | Record | Retrieved as | Design | Population | Route as stated | Dose as stated |
|---|---|---|---|---|---|---|
| `alcohol_iop_fluctuation` | https://www.aao.org/preferred-practice-pattern/primary-open-angle-glaucoma-ppp | not retrieved | not_retrieved | not_retrieved | not_retrieved | not_retrieved |
| `alcohol_iop_fluctuation` | PMID 35101531 | PMC full text | systematic review and meta-analysis | human observational studies (case-control, cross-sectional, cohort); 34 studies in the systematic review, 173,058 participants in the OAG meta-analysis | habitual alcohol consumption (dietary oral); exposure definitions varied across included studies | acute IOP effects reported by dose: <10 g (nonsignificant), 10-30 g (1-4 mmHg IOP reduction), approaching 40 g (up to 6 mmHg); dose-response meta-analysis not performed |
| `antiplatelet_herb_bleeding` | PMID 32478963 | PubMed abstract | systematic review | humans taking warfarin; 149 articles describing 78 herbs, food or dietary supplements | concurrent use of food, herbal or dietary supplement with warfarin (oral route implied, not stated) | not_stated |
| `antiplatelet_herb_bleeding` | PMID 22392461 | PubMed abstract | case report (Naranjo adverse drug reaction probability scale, score 6 = probable) | 71-year-old woman on warfarin | goji (Lycium barbarum) juice consumed orally; goji also traditionally taken as a tea | goji juice drunk for 4 days before hospitalization; quantity not stated |
| `caffeine_iop_monitoring` | https://www.aao.org/preferred-practice-pattern/primary-open-angle-glaucoma-ppp | not retrieved | not_retrieved | not_retrieved | not_retrieved | not_retrieved |
| `caffeine_iop_monitoring` | PMID 30365973 | PubMed abstract | review (summary of current evidence) | not_stated | caffeine (a popular psychostimulant... consumed daily by people worldwide); route not stated | not_stated |
| `caffeine_iop_monitoring` | PMID 39463170 | PMC full text | review | humans: healthy subjects, patients with ocular hypertension, primary open-angle glaucoma, normotensive glaucoma, glaucoma suspects; animal data also cited (male Wistar rats) | dietary oral caffeine (coffee, tea); one cited trial used topical 1% caffeine eye drops | average Western adult intake around 4 mg/kg body weight per day (roughly three cups of coffee for 70 kg); transient IOP elevations after ingesting more than 180 mg of caffeine judged not likely to impact glaucoma progression; advice: less than 180 mg per day in genetically susceptible people |
| `caffeine_iop_monitoring` | PMID 30562241 | PubMed abstract | review (purpose-of-review article) | humans; large population-based studies | dietary: moderate intake of hot tea and coffee (oral) | moderate intake of hot tea and coffee (no amount stated) |
| `ginkgo_anticoag_bleeding` | PMID 40198642 | PMC full text | retrospective observational study (hospital records) | 2,647 prescriptions from patients aged 18+ admitted to Hai Phong International Hospital, Vietnam, January 2022 - December 2023 | Ginkgo biloba extract (EGb) prescribed alone or with other prescription drugs; route not stated | not_stated |
| `ginkgo_anticoag_bleeding` | PMID 18214851 | PubMed abstract | review (of controlled clinical studies and case reports) | humans; controlled clinical studies and case reports, mostly with EGb 761 extract | Ginkgo biloba consumption (oral), co-administered with aspirin or warfarin | not_stated |
| `glycyrrhizin_hypokalemia_cai` | https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e9152bc5-5817-4a6a-9d2a-0dd77074f501 | DailyMed label | regulatory label (FDA DailyMed SPL, acetazolamide tablets) | humans (labelled patient population); note glycyrrhizin/liquorice itself is not mentioned in the label | acetazolamide tablets (oral); parenteral use also referenced; warnings attach to systemic carbonic anhydrase inhibition | glaucoma: 250 mg to 1 g per 24 hours (oral tablets); epilepsy: 8 to 30 mg per kg daily; congestive heart failure: 250 to 375 mg (5 mg/kg) |
| `glycyrrhizin_hypokalemia_cai` | https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=879a3c78-24dd-41f9-8fce-5f3166b0e2f4 | DailyMed label | regulatory label (FDA DailyMed SPL, methazolamide) | humans (labelled patient population) | methazolamide (oral therapeutic dose stated); potassium-losing effect of the drug itself | 50 mg to 100 mg two or three times daily |
| `grapefruit_cyp3a4_oral_bb` | PMID 21142260 | PubMed abstract | review | humans (in vitro and in vivo data compared; variability of enzymes and transporter components in humans) | oral grapefruit juice and grapefruit products; intestinal CYP3A4 inhibition by furanocoumarins | not_stated (magnitude influenced by concentrations of furanocoumarins/flavonoids and the volume of juice consumed; no value given) |
| `grapefruit_cyp3a4_oral_bb` | PMID 9723817 | PMC full text | not_stated (summary/leader piece describing the felodipine interaction studies) | humans (individuals with different enteric CYP3A4 expression) | oral grapefruit juice; oral drug administration (felodipine and other CYP3A4 substrates) | not_stated |
| `grapefruit_cyp3a4_oral_bb` | PMID 10994829 | PubMed abstract | review | humans (general population consuming grapefruit juice) | oral grapefruit juice, a beverage; intestinal CYP3A4 inhibition; P-glycoprotein possibly affected | not_stated |
| `green_tea_juice_pgp_oatp` | PMID 26293093 | PubMed abstract | animal experiment (mice) | mice (n = 20; 4 groups of 5) | tacrolimus 1 mg/kg by intraperitoneal (IP) injection; green tea extract 100 mg/kg by SUBCUTANEOUS injection - not oral intake | tacrolimus 1 mg/kg (IP); green tea extract 100 mg/kg (subcutaneous) |
| `green_tea_juice_pgp_oatp` | PMID 16445594 | PubMed abstract | in vitro (cell culture, LLC-PK1 renal epithelial cells) | LLC-PK1 cell monolayers (porcine proximal tubular epithelial cell line; line stated as 'renal cells') | green tea extract and five tea polyphenols added to cell culture with FK506 (tacrolimus); no in vivo route | FK506 50 microM (41.1 microg/ml); green tea extract 6.25, 12.5, and 25 microg/ml (cell-culture concentrations) |
| `hypotensive_food_additive` | PMID 26764326 | PubMed abstract | updated meta-analysis and review of RCTs | humans; 20 trials with 970 participants (blood pressure meta-analysis); hypertensive subgroups | garlic preparations/supplements (oral); route not stated verbatim in abstract | not_stated (no garlic dose given in the abstract) |
| `hypotensive_food_additive` | PMID 23169470 | PMC full text | double-blind randomised placebo-controlled dose-response trial, 12 weeks | 79 general practice patients with uncontrolled systolic hypertension (trial planned n=84) | oral capsules of aged garlic extract (Kyolic), one/two/four capsules daily, as adjunct to existing antihypertensive medication | one, two or four capsules daily of aged garlic extract (240/480/960 mg containing 0.6/1.2/2.4 mg S-allylcysteine); 2 capsules/day (480 mg) was the significant dose |
| `oxalate_stone_risk_cai` | PMID 26606175 | PubMed abstract | case-control study (registry data) - NOT a case series | idiopathic intracranial hypertension (IIH) patients: 670 potential participants, 19 stone cases during acetazolamide treatment, 40 randomly selected controls | acetazolamide treatment for IIH (route not stated in abstract; daily dosage analyzed as continuous variable) | mean daily acetazolamide dosage analyzed; daily dose NOT significantly related to stone development (OR 0.95, 95% CI 0.86-1.05) |
| `oxalate_stone_risk_cai` | https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e9152bc5-5817-4a6a-9d2a-0dd77074f501 | DailyMed label | regulatory label (FDA DailyMed SPL, acetazolamide tablets) | humans (labelled patient population) | acetazolamide tablets (oral); parenteral use also referenced | glaucoma: 250 mg to 1 g per 24 hours (oral tablets); epilepsy: 8 to 30 mg per kg daily; congestive heart failure: 250 to 375 mg (5 mg/kg) |
| `piperine_pgp_cyp3a4_inhibition` | PMID 12130727 | PubMed abstract | in vitro (Caco-2 cell monolayers and human liver microsomes) | human systems: Caco-2 cells, human liver microsomes (2 livers); prior human data cited (phenytoin, rifampin concentrations in humans) | piperine added to in vitro systems; human relevance framed for oral administration of substrate drugs | in vitro IC50 15.5 microM (digoxin transport) and 74.1 microM (cyclosporine transport); Ki 36 +/- 8 / 49 +/- 6 microM (D-617) and 44 +/- 10 / 77 +/- 10 microM (norverapamil); no human piperine dose in abstract |
| `piperine_pgp_cyp3a4_inhibition` | PMID 39456737 | PMC full text | physiologically based pharmacokinetic (PBPK) modelling and simulation, validated against clinical data | humans (PBPK simulation; validated in Chinese healthy volunteers; cited trials in healthy volunteers) | oral piperine 20 mg/day for 7 days with oral CYP3A4 substrate drugs; cited human study used 20 mg piperine with 2 g curcumin | 20 mg/day piperine for 7 consecutive days (simulation); 20 mg pure piperine powder with 2 g curcumin (Shoba et al. human study); carbamazepine 200 mg with 20 mg/day piperine for 10 days (47% AUC increase) |
| `sjw_cyp3a4_pgp_induction` | PMID 31742659 | PMC full text | not_stated (Br J Pharmacol review-type article; retrieved text declares no study design) | humans: heart transplant and liver transplant patients on cyclosporine; patients on oral contraceptives; 3,250-patient drug-monitoring study cited | oral St John's wort preparations (preparations of SJW), varying hyperforin content | dose threshold stated: no clinically relevant PK interactions at up to 1 mg hyperforin per day; safety threshold of maximum 1 mg hyperforin per day recommended |
| `sjw_cyp3a4_pgp_induction` | PMID 28885074 | PubMed abstract | review (of human pharmacokinetic studies) | humans; clinical studies of SJW co-administration | oral St John's wort preparations (different SJW preparations) co-administered with conventional drugs | not_stated (preparations differ; no dose values in abstract) |
| `tannin_chelation_oral` | https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e9152bc5-5817-4a6a-9d2a-0dd77074f501 | DailyMed label | regulatory label (FDA DailyMed SPL, acetazolamide tablets) | humans (labelled patient population) | acetazolamide tablets (oral); label documents one GI-absorption drug interaction (primidone) but says nothing about tea, tannins or polyphenols | glaucoma: 250 mg to 1 g per 24 hours (oral tablets); epilepsy: 8 to 30 mg per kg daily |
| `tannin_chelation_oral` | PMID 29405736 | PubMed abstract | review | cell culture, animal and human studies (polyphenol bioavailability) | oral polyphenol intake (low oral bioavailability of polyphenols themselves); abstract does not address chelation of co-administered drugs | not_stated |
| `turmeric_cyp3a4_immunosuppressant` | PMID 28734960 | PubMed abstract | review (database search of PubMed, Scopus, Science Direct) | humans and preclinical studies; only one clinical trial showed a significant alteration of conventional drugs with curcumin | oral curcumin (extracted from turmeric, a spice) concomitantly used with pharmacological agents | not_stated |
| `tyramine_maoi_context` | PMID 2666453 | PubMed abstract | not_stated (historical/summary account of the MAOI-tyramine interaction) | humans (patients on MAOIs; clinicians) | food containing tyramine combined with MAOI (dietary oral) | not_stated (dietary recommendations based on bioactive amine content of foods; no values in abstract) |
| `tyramine_maoi_context` | PMID 28148312 | PubMed abstract | not_stated (record retrieved contains only citation and comment links) | not_stated | not_stated | not_stated |
| `tyramine_maoi_context` | PMID 14163106 | PubMed abstract | not_stated (PubMed record without abstract; journal citation only) | not_stated | not_stated | not_stated |
| `vitamin_k_warfarin_surgery` | https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=91fa852c-b43d-4a55-983b-74aa6827125d | DailyMed label | regulatory label (FDA DailyMed SPL, COUMADIN/warfarin; boxed warning for bleeding) | humans (labelled patient population) | oral warfarin (COUMADIN tablets; IV route also described); dietary vitamin K as the food arm | warfarin dose individualized by INR response; target INR 2.5 (range 2.0-3.0) for VTE; increased vitamin K intake listed as a factor decreasing INR response; no dietary vitamin K threshold stated |
| `vitamin_k_warfarin_surgery` | PMID 32478963 | PubMed abstract | systematic review | humans taking warfarin; 149 articles describing 78 herbs, food or dietary supplements | concurrent use of food, herbal or dietary supplement with warfarin | not_stated |
| `vitamin_k_warfarin_surgery` | PMID 25640094 | PMC full text | review (educational paper for Western physicians) | humans (patients on warfarin using Chinese herbal medicines) | warfarin co-administered with Chinese herbs (traditional Chinese medicine); route not stated | not_stated |
| `water_loading_iop_transient` | https://www.aao.org/preferred-practice-pattern/primary-open-angle-glaucoma-ppp | not retrieved | not_retrieved | not_retrieved | not_retrieved | not_retrieved |
| `water_loading_iop_transient` | https://www.aao.org/preferred-practice-pattern/primary-open-angle-glaucoma-ppp | not retrieved | not_retrieved | not_retrieved | not_retrieved | not_retrieved |
| `water_loading_iop_transient` | https://www.aao.org/preferred-practice-pattern/primary-open-angle-glaucoma-ppp | not retrieved | not_retrieved | not_retrieved | not_retrieved | not_retrieved |
| `water_loading_iop_transient` | https://www.aao.org/preferred-practice-pattern/primary-open-angle-glaucoma-ppp | not retrieved | not_retrieved | not_retrieved | not_retrieved | not_retrieved |

Retrieved: 32 of 38 records.

---

## 4. What this map does not fix

Three limits remain, and they are stated rather than resolved:

1. **Dose–exposure–outcome relationships.** Doses are now recorded where a source reports one, but they are the doses of the source studies, mostly of the drug rather than of the food, and the system models no dose: culinary and supplement exposures share a grade. For four rules (water loading; the liquorice arm of the hypokalaemia rule; the tea arm of the tannin rule; grapefruit) no amount is stated in any retrieved source.
2. **Per-herb evidence inside class-flag rules.** `antiplatelet_herb_bleeding` covers goji, danshen, ginger, turmeric and saffron under one flag, but case-level evidence exists for goji only; this is a class-level extrapolation.
3. **Probability of the outcome.** No rule carries an incidence estimate, so a HIGH with a rare outcome and a HIGH with a common one are indistinguishable in the output.

Two further points came out of re-reading the sources and are recorded on the cards: for the green-tea rule the cited studies do not test the claimed transporter mechanism, and for the turmeric rule the cited review does not name immunosuppressants among the drugs studied.
