# Table 3. Evaluation layers: size, reference kind and the claim each supports

| Layer | Cases | Reference level (HIGH/MEDIUM/LOW) | Reference kind | Construction | Supports | Does not support |
|---|---|---|---|---|---|---|
| Development (tuning only) | 321 | 61/86/174 | Design label | design-table severity with escalation | rule development; archived calibration | validation of any kind |
| Internal consistency test | 233 | 53/53/127 | Design label | rule severity plus escalation | design conformance | validation of any kind |
| Negative controls | 186 | no risk grade | Label absence | label-absence matching | alert discipline | pharmacological safety |
| Out-of-scope rejection | 115 | expected UNKNOWN | Expected UNKNOWN | pairs outside the registry | scope-gate conformance | pharmacological safety |
| External series: published case reports | 7 | 6/1/0 | Literature-derived, provisional | author-assigned from the case report and abstract; includes the remediation case (turmeric × tacrolimus, PMID 28104136) | a descriptive case series | an external accuracy estimate |
| External series: registry-scope pairs | 24 | 9/15/0 | Catalogue-derived, not externally verified | the catalogue's own severity | catalogue consistency | clinical correctness |

Reference provenance defines what agreement means: design-label and catalogue-derived layers test conformance, the literature-derived subset is a provisional case series, and only the two safety layers test behaviour on labels the system did not derive. The two external subsets are reported separately throughout (§3.8); provenance definitions are in Supplement S3.
