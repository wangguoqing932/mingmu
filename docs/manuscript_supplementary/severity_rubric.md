# Supplementary S4. Interaction severity rubric

> **Purpose.** This document defines HIGH / MEDIUM / LOW / UNKNOWN, states whether the criteria consider
> clinical consequence, probability, evidence quality, dose, duration and patient-specific risk,
> and distinguishes severity from the strength of supporting evidence.
>
> This document states the rubric the shipped catalogue implements, what each level means
> operationally, which of the six elements the system actually encodes, and — explicitly —
> which it does not.

---

## 1. What severity is in this system

Severity is a **fixed attribute of each rule** in the rule file (`configs/rules.yaml`,
field `severity`). It is assigned when the rule is authored, from the mechanism and the
clinical consequence it implies. It is **not computed at inference time**, and it is **not
derived from retrieval, from the LLM arbiter, or from the evidence returned for a query**.

The strength of the supporting evidence is tracked **separately** and affects only the
reported **confidence** score, never the level. The two axes are therefore:

| Axis | Where it lives | What it decides |
|---|---|---|
| Severity | `severity` field of a rule | the risk level HIGH / MEDIUM / LOW |
| Evidence strength | `confidence` (continuous, 0–1) | how strongly the output is supported; shown to the reader, never used to grade |

This separation is deliberate: a weakly evidenced HIGH stays HIGH (it is flagged as weakly
supported), and a well-evidenced LOW stays LOW. The system does not let a strong citation
upgrade a mild interaction, nor a thin citation downgrade a serious one.

---

## 2. Operational definitions

### HIGH

**Definition.** Exposure carries a plausible risk of a clinically serious outcome — bleeding
requiring intervention, electrolyte disturbance capable of precipitating arrhythmia,
transplant-rejection or calcineurin-inhibitor toxicity, or anticoagulation failure — and the
mechanism is established at the level of the drug class rather than a single report.

**Operational rule in the catalogue.** Assigned to 6 of 16 rules:
`glycyrrhizin_hypokalemia_cai`, `vitamin_k_warfarin_surgery`, `antiplatelet_herb_bleeding`,
`turmeric_cyp3a4_immunosuppressant`, `sjw_cyp3a4_pgp_induction`,
`piperine_pgp_cyp3a4_inhibition`.

**What the reader should do.** Do not treat as background risk; the report names the
mechanism and the evidence, and the arbiter cannot downgrade a HIGH to LOW.

### MEDIUM

**Definition.** Exposure may meaningfully alter efficacy or tolerability and warrants a
monitoring or timing recommendation, but the expected consequence is usually reversible or
manageable without interrupting therapy.

**Operational rule.** Assigned to 7 of 16 rules:
`caffeine_iop_monitoring`, `oxalate_stone_risk_cai`, `hypotensive_food_additive`,
`grapefruit_cyp3a4_oral_bb`, `green_tea_juice_pgp_oatp`, `tyramine_maoi_context`,
`ginkgo_anticoag_bleeding`.

**What the reader should do.** Actionable advice (limit, separate in time, monitor a
parameter); not an instruction to stop therapy.

### LOW

**Definition.** Exposure has a documented but small or transient effect, or affects the
interpretation of a monitoring measurement rather than the therapy itself.

**Operational rule.** Assigned to 3 of 16 rules:
`alcohol_iop_fluctuation`, `water_loading_iop_transient`, `tannin_chelation_oral`.

**Important caveat, stated because it is easy to misread.** LOW in this catalogue means
"graded, with a small expected effect". It does **not** mean "no interaction". A pair that
matches no rule at all is *not* LOW by evaluation — it returns LOW with **confidence 0**,
which the report labels as unevaluated. See §5.

### UNKNOWN

**Definition.** The system declines to grade. Used in three situations:

1. **Entity outside the registry.** Deterministic scope gate; no grading is attempted.
2. **Arbiter returns unknown.** Permitted when the supplied evidence contradicts the rule
   mechanism, with the contradiction cited.
3. **Retrieval and rule signal both absent for an in-registry pair** — reported as
   unevaluated rather than as a graded LOW.

---

## 3. Which of the six elements the system encodes

Six elements bear on a severity judgement. The catalogue
encodes three of them directly, one partially, and two not at all. This table is the honest
accounting.

| Element | Encoded? | How |
|---|---|---|
| **Clinical consequence** | **Yes** | The primary basis of the `severity` assignment; the mechanism's expected outcome determines the level (see §2). |
| **Probability of occurrence** | **No** | Not modelled. The catalogue has no incidence or frequency field. A HIGH is HIGH whether the event is common or rare. This is a real limitation: a rare serious event and a frequent serious event receive the same grade. |
| **Quality of evidence** | **Partially** | Evidence is graded A–E and this drives `confidence`, and Supplement S2 gives each rule an evidence-directness grade. It does **not** modify `severity` — deliberately, so that thin evidence cannot silently downgrade a serious interaction. |
| **Dose** | **No** | Not modelled. Rules fire on mechanism flags, not on quantity. Where a source reports a dose it is recorded in S2; where it does not, S2 says "not reported". The system cannot distinguish culinary from supplemental intake. |
| **Duration of exposure** | **No** | Not modelled. The system does not distinguish a single serving from chronic daily intake. |
| **Patient-specific risk factors** | **Yes** | Four factors are modelled with an explicit escalation map (§4). |

### Consequence of the three gaps

Probability, dose and duration are the three dimensions a clinical pharmacist would weigh
most heavily. Because they are absent, **the same grade is issued for exposures of very
different magnitude**. The catalogue is therefore a mechanism-based triage layer, not a
quantitative risk estimate. This is why the paper calls the output a screening grade rather
than a risk score, and why the escalation map exists: patient factors are the only
quantitative modifier the system has.

---

## 4. Patient-factor escalation map

Four factors are modelled. Escalation is explicit in the rule file (`patient_factors` and
`escalation_map` fields), and there is a code-enforced safety floor: a HIGH reached through
patient-factor escalation cannot be downgraded by the arbiter.

| Patient factor | Rules that respond | Effect |
|---|---|---|
| `elderly_65_plus` | `caffeine_iop_monitoring`, `hypotensive_food_additive` | Listed as a matching factor; the escalated verdict is the most stable part of the system (elderly subgroup reached 100% case-level conformance versus 86.5% in the general subgroup) |
| `renal_impairment` | `glycyrrhizin_hypokalemia_cai`, `oxalate_stone_risk_cai` | Explicit escalation to HIGH via `escalation_map` |
| `long_term_anticoagulation` | `vitamin_k_warfarin_surgery`, `antiplatelet_herb_bleeding`, `ginkgo_anticoag_bleeding` | Listed as a matching factor |
| `diabetic` | `water_loading_iop_transient`, `glycyrrhizin_hypokalemia_cai` | Context flag; for water loading it is the escalation rationale (osmotic load intersecting glycaemic management) |

**Rationale for the escalation direction.** Escalation is one-directional: factors raise,
never lower. A patient with a risk factor is not reassured by the system — the asymmetry is
intentional and matches the safety-first position stated in §2.4 of the paper.

**What the map does not do.** It is not a validated risk score. The factors were selected
for clinical salience in glaucoma pharmacotherapy, not derived from a predictive model, and
their effect sizes are not estimated. A patient with two factors does not escalate twice.

---

## 5. Severity is not evaluation: the unevaluated default

A point the paper states explicitly: **firing no rule is not a finding of low risk.**

- 35 of 133 food/herb entries carry any mechanism flag.
- The 16 rules can reach **473 of the 8,246** in-registry pairs (5.7%).
- A pair in the remaining 94.3% returns **LOW with confidence 0.0**.

The report distinguishes the two cases: a graded LOW carries a rule identifier and a
non-zero confidence; an unevaluated pair carries no fired rule and zero confidence, and is
labelled as outside the evaluated set. The 186 negative controls used in the evaluation are
all engine-zero-signal pairs (930/930 predictions), which is why the reported specificity of
1.00 is described in the paper as *by construction* and not as clinical specificity.

---

## 6. Summary for the reader

1. Severity is a fixed, authored attribute of each rule; it is not computed from evidence.
2. Evidence strength is a separate axis and affects only confidence.
3. Probability, dose and duration are **not modelled** — the grade is mechanism-based, not
   quantitative.
4. Patient factors escalate but never de-escalate, and a patient-factor-backed HIGH cannot
   be downgraded.
5. An unflagged pair is **unevaluated**, not low-risk, and the report says so.
