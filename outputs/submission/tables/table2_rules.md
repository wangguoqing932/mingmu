# Table 2. Rule catalogue (16 rules) with interaction class, evidence directness and route basis

| rule_id | severity | interaction_class | risk_type | evidence_directness | route_basis | entity_a_flags | entity_b_flags | patient_factors | escalation_map | citation_count |
|---|---|---|---|---|---|---|---|---|---|---|
| caffeine_iop_monitoring | medium | food–disease (IOP) | pharmacodynamic_iop | C (human epidemiological; IOP endpoint) | dietary oral; no drug-route requirement | caffeine_xanthine | any_iop_lowering | elderly_65_plus | - | 4 |
| alcohol_iop_fluctuation | low | food–disease (IOP) | pharmacodynamic_iop | C (human epidemiological; IOP endpoint) | dietary oral; no drug-route requirement | alcohol | any_iop_lowering | - | - | 2 |
| water_loading_iop_transient | low | food–disease (IOP) | physiological_iop | C (human physiological; IOP endpoint) | dietary oral; no drug-route requirement | hyperosmotic_load | any_iop_lowering | diabetic | - | 4 |
| glycyrrhizin_hypokalemia_cai | high | food–drug | pharmacodynamic_electrolyte | B (regulatory labelling) | label warning attaches to systemic CAIs | glycyrrhizin_licorice | carbonic_anhydrase_inhibitor | diabetic | {'renal_impairment': 'high'} | 2 |
| oxalate_stone_risk_cai | medium | food–drug | physiological_nephrolithiasis | B (case series + labelling) | evidence from oral acetazolamide | high_oxalate_food | carbonic_anhydrase_inhibitor | - | {'renal_impairment': 'high'} | 2 |
| vitamin_k_warfarin_surgery | high | food–drug | pharmacodynamic_anticoagulant | A (labelling + systematic review) | oral warfarin with dietary intake | high_vitamin_k | vitamin_k_sensitive_anticoagulant | long_term_anticoagulation | - | 3 |
| antiplatelet_herb_bleeding | high | food–drug | pharmacodynamic_bleeding | A (case report + systematic review) | oral antithrombotic with oral herb | circulation_activating_herb | antiplatelet_anticoagulant; anticoagulant_context | long_term_anticoagulation | - | 2 |
| hypotensive_food_additive | medium | food–drug | pharmacodynamic_hypotension | C (RCT of the food, not of the combination) | food oral; drug arm is topically applied with systemic absorption | hypotensive_food | systemic_hypotensive_relevance | elderly_65_plus | - | 2 |
| grapefruit_cyp3a4_oral_bb | medium | food–drug | pharmacokinetic_cyp3a4 | B (human PK, intestinal mechanism) | **requires oral β-blocker; dormant for topical agents** | flavonoid_cyp3a4_inhibitor_grapefruit | oral_beta_blocker | - | - | 3 |
| green_tea_juice_pgp_oatp | medium | food–drug | pharmacokinetic_transporter | **D (murine and cell-culture only)** | no human route or dose established | pgp_oatp_modulating_food | immunosuppressant_context | - | - | 2 |
| turmeric_cyp3a4_immunosuppressant | high | food–drug | pharmacokinetic_cyp3a4 | A (human PK review) | oral curcumin with oral immunosuppressant | cyp3a4_inhibitor | immunosuppressant_context | - | - | 1 |
| tyramine_maoi_context | medium | food–drug | pharmacodynamic_tyramine | A in the abstract; **D for this system (no MAOI in registry)** | oral MAOI with dietary tyramine | tyramine_rich | maoi_context | - | - | 3 |
| tannin_chelation_oral | low | food–drug | physicochemical_chelation | C (general bioavailability evidence) | requires oral drug (`oral_absorption_sensitive`) | tannin_rich | oral_absorption_sensitive | - | - | 2 |
| sjw_cyp3a4_pgp_induction | high | food–drug | pharmacokinetic_cyp3a4_induction | B (human induction evidence) | oral St John's wort with oral immunosuppressant | sjw_cyp3a4_pgp_inducer | immunosuppressant_context | - | - | 2 |
| ginkgo_anticoag_bleeding | medium | food–drug | pharmacodynamic_bleeding | C (human evidence inconsistent) | oral ginkgo with oral antithrombotic | ginkgo_leaf_antiplatelet | antiplatelet_anticoagulant; anticoagulant_context | long_term_anticoagulation | - | 2 |
| piperine_pgp_cyp3a4_inhibition | high | food–drug | pharmacokinetic_transporter | B (human in-vitro + PBPK prediction) | oral pepper with oral substrate | piperine_pgp_cyp3a4_inhibitor | immunosuppressant_context | - | - | 2 |

**n = 16 rules; 38 rule-level citations** (27 multi-source verified + 11 authoritative-report; the
turmeric rule added during remediation carries one).


`interaction_class` separates true food–drug interactions from dietary effects on the disease
endpoint: **3 of 16 rules are food–disease (IOP physiology)**, not drug interactions, and are
labelled so the reader does not read them as pharmacokinetic or pharmacodynamic interactions
with the drop.

`evidence_directness` grades how directly the cited evidence establishes the claimed
interaction (A direct clinical in the same route context … D mechanistic inference only); the
per-rule justification, species, route and dose are in Supplement S2. **8 of 16 rules rest
wholly or partly on indirect evidence (C–D)**; the two grade-D rules are marked explicitly —
`green_tea_juice_pgp_oatp` cites a murine nephroprotection study and a cell-culture study that
establish neither the human transporter mechanism nor a dose, and
`tyramine_maoi_context` has strong evidence but no reachable partner in this registry.

`route_basis` records the administration-route premise each rule needs. Two rules are
route-gated and therefore **cannot fire on topical ophthalmic therapy**:
`grapefruit_cyp3a4_oral_bb` requires an oral β-blocker (none in the registry, so it is
dormant) and `tannin_chelation_oral` requires an oral absorption-sensitive drug. The system therefore performs no
oral-to-topical extrapolation.

**Severity is a fixed attribute of the rule catalogue, not a function of evidence strength**;
evidence strength enters only the confidence score. Operational definitions and the
elements that are *not* modelled (probability, dose, duration) are in Supplement S4.
