# Supplementary S4. Interaction severity rubric

> **Purpose.** Defines HIGH / MEDIUM / LOW / UNKNOWN, states which of the six severity elements the catalogue encodes, gives the patient-factor escalation map, and separates severity from the strength of supporting evidence.

---

## 1. What severity is in this system

Severity is a **fixed attribute of each rule** in the rule file (`configs/rules.yaml`, field `severity`), assigned when the rule is authored from the mechanism and the clinical consequence it implies. It is **not computed at inference time** and **not derived from retrieval, from the LLM arbiter, or from the evidence returned for a query**. Evidence strength is tracked **separately** and affects only the reported **confidence** score, never the level: a weakly evidenced HIGH stays HIGH, and a well-evidenced LOW stays LOW.

| Axis | Where it lives | What it decides |
|---|---|---|
| Severity | `severity` field of a rule | the risk level HIGH / MEDIUM / LOW |
| Evidence strength | `confidence` (continuous, 0–1) | how strongly the output is supported; shown to the reader, never used to grade |

---

## 2. Operational definitions

| Level | Definition | Rules in the catalogue | What the reader should do |
|---|---|---|---|
| HIGH | Exposure carries a plausible risk of a clinically serious outcome — bleeding requiring intervention, electrolyte disturbance capable of precipitating arrhythmia, transplant-rejection or calcineurin-inhibitor toxicity, or anticoagulation failure — through a class-level mechanism (transporter or CYP3A4 modulation, electrolyte loss, anticoagulant or antiplatelet effect) rather than an idiosyncratic single observation. Outcome evidence for the specific pair is not required; for `turmeric_cyp3a4_immunosuppressant` it rests on a single case report (Supplement S2). | 6 of 16: `glycyrrhizin_hypokalemia_cai`, `vitamin_k_warfarin_surgery`, `antiplatelet_herb_bleeding`, `turmeric_cyp3a4_immunosuppressant`, `sjw_cyp3a4_pgp_induction`, `piperine_pgp_cyp3a4_inhibition` | Do not treat as background risk; the report names the mechanism and the evidence, and the arbiter cannot downgrade a HIGH to LOW. |
| MEDIUM | Exposure may meaningfully alter efficacy or tolerability and warrants a monitoring or timing recommendation; the expected consequence is usually reversible or manageable without interrupting therapy. | 7 of 16: `caffeine_iop_monitoring`, `oxalate_stone_risk_cai`, `hypotensive_food_additive`, `grapefruit_cyp3a4_oral_bb`, `green_tea_juice_pgp_oatp`, `tyramine_maoi_context`, `ginkgo_anticoag_bleeding` | Actionable advice (limit, separate in time, monitor a parameter); not an instruction to stop therapy. |
| LOW | Exposure has a documented but small or transient effect, or affects the interpretation of a monitoring measurement rather than the therapy itself. LOW means "graded, with a small expected effect", not "no interaction": a pair that matches no rule returns LOW with **confidence 0**, which the report labels as unevaluated (§5). | 3 of 16: `alcohol_iop_fluctuation`, `water_loading_iop_transient`, `tannin_chelation_oral` | — |
| UNKNOWN | The system declines to grade, in two situations: an entity outside the registry (deterministic scope gate; no grading is attempted), or an arbiter return of unknown, permitted when the supplied evidence contradicts the rule mechanism, with the contradiction cited. An in-registry pair that fires no rule is **not** an UNKNOWN (see LOW). | — | — |

One assignment departs from the MEDIUM definition: `tyramine_maoi_context` is carried at MEDIUM although hypertensive crisis would meet the HIGH definition, because the rule has no MAO inhibitor in the registry and reaches 0 pairs; its grade reflects applicability in this system, not the clinical consequence of the interaction (§2.2 of the paper; Supplement S2).

---

## 2.1 Decision rule for reference grades (the seven literature cases)

The seven literature-derived reference grades in the external series are constructed by an explicit decision rule rather than by a global impression. Each case is first coded on two evidence attributes; the rule then maps the pair to a reference level. The per-case coding and sources are in Supplement S11.

**Attribute 1 — outcome domain.**

- **O3 (serious):** bleeding requiring intervention or hospital admission; an electrolyte disturbance capable of precipitating arrhythmia; transplant rejection or calcineurin-inhibitor toxicity; anticoagulation failure; or a ≥2-fold exposure change of a narrow-therapeutic-index drug.
- **O2 (moderate):** a clinically meaningful change in efficacy or tolerability requiring monitoring or timing separation; usually reversible or manageable without interrupting therapy.
- **O1 (minor):** a documented small or transient effect, or an effect on a monitoring measurement only.
- **O0 (not an interaction report):** the report does not report the pair, or reports no interaction.

**Attribute 2 — attribution.**

- **A1 (supported):** temporal relationship plus dechallenge/rechallenge, or a controlled exposure change (concentration change with no dose change), or an explicit regulatory-label/database listing of the pair.
- **A2 (plausible):** temporal relationship plus a plausible mechanism; alternative causes not fully excluded.
- **A3 (weak):** association only, no case detail, or a likely alternative cause.

| Outcome domain | A1 supported | A2 plausible | A3 weak or no case detail |
|---|---|---|---|
| O3 serious | HIGH | HIGH (provisional) | HIGH only if a regulatory label or external database lists the pair; otherwise insufficient evidence — no grade assigned |
| O2 moderate | MEDIUM | MEDIUM (provisional) | insufficient evidence, unless a label/database lists the pair → MEDIUM |
| O1 minor | LOW | LOW | insufficient evidence |
| O0 not an interaction report | not an interaction report — excluded from the interaction reference | — | — |

An item whose report does not concern the pair (O0) is not used to derive an interaction grade; if such an item remains in a pre-specified evaluation series, its level is explicitly labelled as a rule-design reference (for example the food–disease IOP rule for caffeine × dorzolamide) rather than as a literature-derived interaction grade.

## 2.2 Certainty is a separate axis

The severity grade answers "if the interaction occurs, how serious is the clinical consequence?"; **certainty** answers "how strong is the evidence that the interaction occurs?". The two are recorded separately in each evidence dossier (Supplement S11).

- **high:** a regulatory label statement plus consistent independent reports, or a controlled pharmacokinetic study.
- **moderate:** a single case report with exposure details (dose/route/timing), a plausible mechanism and a temporal relationship; or a single case report whose abstract gives route, timing, outcome and a concentration change or dechallenge/rechallenge but not the dose, with a plausible mechanism and a temporal relationship; or external anchors concordant with the grade.
- **low:** a single case report missing exposure details or with unexcluded confounders that does not meet the moderate criterion above; a class-level statement without case detail; or one external anchor concordant.
- **very low:** abstract-only with no case detail; external sources disagree with each other; or the report does not concern the pair.

Certainty never changes the severity grade.

---

## 3. Which of the six elements the system encodes

| Element | Encoded? | How |
|---|---|---|
| **Clinical consequence** | **Yes** | The primary basis of the `severity` assignment; the mechanism's expected outcome determines the level (see §2). |
| **Probability of occurrence** | **No** | Not modelled. The catalogue has no incidence or frequency field. A HIGH is HIGH whether the event is common or rare. |
| **Quality of evidence** | **Partially** | Evidence is graded A–E and drives `confidence`, and Supplement S2 gives each rule an evidence-directness grade. It does **not** modify `severity`. |
| **Dose** | **No** | Not modelled. Rules fire on mechanism flags, not on quantity. The system cannot distinguish culinary from supplemental intake. |
| **Duration of exposure** | **No** | Not modelled. The system does not distinguish a single serving from chronic daily intake. |
| **Patient-specific risk factors** | **Yes** | Four factors are modelled with an explicit escalation map (§4). |

Because probability, dose and duration are absent, **the same grade is issued for exposures of very different magnitude**: the catalogue is a mechanism-based triage layer, not a quantitative risk estimate, and the paper calls its output a screening grade rather than a risk score.

---

## 4. Patient-factor escalation map

| Patient factor | Rules that respond | Effect |
|---|---|---|
| `elderly_65_plus` | `caffeine_iop_monitoring`, `hypotensive_food_additive` | Raises the rule one level (`medium` → `high`; `patient_factors` field). For `hypotensive_food_additive` the escalation rests on the rule's rationale (postural hypotension and fall risk in older adults); for `caffeine_iop_monitoring` the cited sources report a transient, clinically insignificant IOP rise (Supplement S2), and the escalation is a safety-first design choice. The patient-factor-escalated HIGHs — not the subgroup as a whole — are the stable graded part: the 16 patient-factor-escalated HIGH cases (80/80 seed-items) are correct with and without arbitration, whereas under the rule-only configuration the elderly subgroup as a whole is 16/18 (88.9%) versus 200/215 (93.0%) in the general subgroup. |
| `renal_impairment` | `glycyrrhizin_hypokalemia_cai`, `oxalate_stone_risk_cai` | Explicit escalation to HIGH via `escalation_map` |
| `long_term_anticoagulation` | `vitamin_k_warfarin_surgery`, `antiplatelet_herb_bleeding`, `ginkgo_anticoag_bleeding` | Matches `ginkgo_anticoag_bleeding` and escalates MEDIUM→HIGH; the vitamin-K and antiplatelet rules are already HIGH |
| `diabetic` | `water_loading_iop_transient`, `glycyrrhizin_hypokalemia_cai` | Matches `water_loading_iop_transient` and escalates LOW→MEDIUM; `glycyrrhizin_hypokalemia_cai` is already HIGH |

Escalation is one-directional (factors raise, never lower), with a code-enforced safety floor: a HIGH reached through patient-factor escalation cannot be downgraded by the arbiter. The map is not a validated risk score: the factors were selected for clinical salience in glaucoma pharmacotherapy, their effect sizes are not estimated, and a patient with two factors does not escalate twice.

---

## 5. Severity is not evaluation: the unevaluated default

**Firing no rule is not a finding of low risk.** 35 of 133 food/herb entries carry any mechanism flag, so the 16 rules reach **473 of the 8,246** in-registry pairs (5.7%); a pair in the remaining 94.3% returns **LOW with confidence 0.0** and is labelled as outside the evaluated set, whereas a graded LOW carries a rule identifier and a non-zero confidence. The 186 negative controls are all engine-zero-signal pairs (930/930 predictions), which is why the reported specificity of 1.00 is *by construction* and not clinical specificity.
