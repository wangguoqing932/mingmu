# Table 1. Registry coverage

| Side | Entries | With mechanism flags | Without flags | Source |
|---|---|---|---|---|
| A (foods / herbs) | 133 | 35 | 98 | NHC diet-therapy catalogue (106 entries) plus 27 evidence-extended additions |
| B (drugs: 55 ophthalmic + 7 oral comorbidity) | 62 | 62 | 0 | DailyMed labels, AAO PPP and textbooks; 38 class labels |

Mechanism flags are the entity attributes the 16 rules match on: each rule names the flag it tests in `entity_a_flags`/`entity_b_flags`, recorded per rule in the delivered rule file `reviewer_package/rules/rules_shipped.yaml` (the typeset Table 2 is an 8-column excerpt and omits those two columns, as its footnote states). Only 35 of the 133 food/herb entries carry a flag, so the rules reach 473 of 8,246 in-registry pairs (5.7%); the rest fire no rule and return LOW with confidence 0 internally, but the report displays them as NOT EVALUATED (no rule fired / not evaluated) — silence is not evidence of safety (§2.2, §3.3; Limitation 4).
