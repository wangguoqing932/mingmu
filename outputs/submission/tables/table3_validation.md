# Table 3. Reference-label distribution per evaluation layer

| Layer | Role | Label semantics | Level / status | Cases | Reference provenance |
|---|---|---|---|---|---|
| dev | dev_tuning | gold_risk_level | high | 61 | design label (guideline-derived development table) |
| dev | dev_tuning | gold_risk_level | low | 174 | design label (guideline-derived development table) |
| dev | dev_tuning | gold_risk_level | medium | 86 | design label (guideline-derived development table) |
| intval | internal | gold_risk_level | high | 53 | design label (design intent, scored as conformance) |
| intval | internal | gold_risk_level | low | 127 | design label (design intent, scored as conformance) |
| intval | internal | gold_risk_level | medium | 53 | design label (design intent, scored as conformance) |
| negval | in_scope_negative | expected(negative_control) | low | 186 | label absence (not evidence of absence) |
| layer1 | out_of_scope_detection | expected_behavior | UNKNOWN | 115 | expected UNKNOWN (scope-gate target) |
| inscope-literature | in_scope_positive | literature-derived | high | 6 | literature-derived, provisional; includes the remediation case (development), turmeric × tacrolimus (PMID 28104136) |
| inscope-literature | in_scope_positive | literature-derived | medium | 1 | literature-derived, provisional |
| inscope-registry | catalogue_consistency | rule severity (catalogue) | high | 9 | catalogue-derived, not externally verified |
| inscope-registry | catalogue_consistency | rule severity (catalogue) | medium | 15 | catalogue-derived, not externally verified |

The layers differ in what a label means: `dev` and `intval` levels are rule-derived design
labels, `negval` is label absence, `layer1` expects UNKNOWN, and the 31-item external in-registry
series splits into 7 literature-derived references and 24 catalogue-severity references. Only
those seven rest on a literature reference, and they are a provisional case series: 7/7 at
case-level majority (Wilson 95% CI 0.646–1.000), not an external accuracy estimate.

**What each provenance can support.**

- *Design label (development set and design intent).* The level was fixed by the study design,
  not observed in patients, and for `intval` it follows from the rule engine's own severity and
  escalation map. The reference therefore shares its origin with the rule engine, so agreement
  measures design conformance, not clinical validity.
- *Label absence.* The 186 negative controls are in-registry pairs whose drug label carries no
  food warning and whose food carries no mechanism flag. The engine fires zero rule signals in
  all 930 predictions, so the specificity of 1.00 is fixed by construction rather than measured
  against an independent standard; absence of a label statement is not evidence of absence of an
  interaction.
- *Expected UNKNOWN.* The 115 rejection-layer cases fall outside the registry, and the correct
  top-level answer is UNKNOWN. A system answering UNKNOWN unconditionally would score
  identically, so this layer is a component (conformance) test of the scope gate.
- *Literature-derived, provisional.* These levels were assigned by the authors from the
  published case report and its abstract. They are not adjudicated and no independent external
  cohort exists.
- *Catalogue-derived, not externally verified.* These 24 in-registry pairs are combinations for
  which the systematic search found no published case report. Their reference level is the rule
  catalogue's own severity, so agreement measures consistency with the catalogue and not clinical
  correctness. The layer is circular by design; it is reported as a catalogue-consistency check,
  not as evidence that the catalogue's severity is clinically correct.

**Remediation case (development).** One of the seven literature items, turmeric × tacrolimus
(PMID 28104136), is a remediation case: in the pre-repair rounds it was graded LOW against a
HIGH literature reference, which exposed a gap between the flag catalogue and the rule engine,
and the gap was closed by adding the turmeric rule. It is therefore a development case rather
than independent evidence, and the text reports a sensitivity analysis that excludes it: six
cases, all correct at case level (6/6; Wilson 95% CI 0.610–1.000), 30 predictions, accuracy
0.900, and 3/30 under-warnings (0.100).

**Catalogue-derived, not externally verified.** This applies to the 24 `inscope-registry`
items. Their agreement figure (23/24 case-level, Wilson 95% CI 0.798–0.993) is a
catalogue-consistency result whose reference is the rule file itself; it is not an external
verification and does not support a statement about clinical correctness.

Limitation (see §4). No adjudicated reference standard exists: every level above is a design
label, label absence, an expected behaviour, a provisional literature-derived grade, or the
catalogue's own severity. The evidence base is therefore narrower than any accuracy figure
read from this table, and no independent external cohort exists.
