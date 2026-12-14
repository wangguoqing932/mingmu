# Table 5. Failure root cause of every case-level discordant item

| # | Pair | Set | Error | Reference → majority | Root cause | Remediation |
|---|---|---|---|---|---|---|
| 1 | onion × clonidine (ophthalmic) (`inscope_ext_yangcong_clonidine-eye`) | inscope | Under-warning (FN) | medium → low | C1 | R1 |
| 2 | black tea × glycerol (`intval_0012`) | intval | Under-warning (FN) | medium → low | C1 | R1 |
| 3 | red wine × bimatoprost/timolol (`intval_0021`) | intval | Over-warning (FP) | low → medium | C2 | R2 |
| 4 | alcohol × physostigmine (`intval_0022`) | intval | Over-warning (FP) | low → medium | C2 | R2 |
| 5 | alcohol × methazolamide (`intval_0023`) | intval | Over-warning (FP) | low → medium | C2 | R2 |
| 6 | red wine × timolol (`intval_0026`) | intval | Over-warning (FP) | low → medium | C2 | R2 |
| 7 | red wine × brinzolamide (`intval_0027`) | intval | Over-warning (FP) | low → medium | C2 | R2 |
| 8 | rapid water loading × latanoprost/timolol (`intval_0028`) | intval | Under-warning (FN) | medium → low | C3 | R3 |
| 9 | rapid water loading × bimatoprost/timolol (`intval_0030`) | intval | Under-warning (FN) | medium → low | C3 | R3 |
| 10 | rapid water loading × betaxolol (`intval_0032`) | intval | Under-warning (FN) | medium → low | C3 | R3 |
| 11 | sugar-sweetened beverage × dichlorphenamide (`intval_0036`) | intval | Over-warning (FP) | low → medium | C2 | R2 |
| 12 | licorice × brinzolamide/timolol (`intval_0040`) | intval | Under-warning (FN) | high → medium | C1 | R1 |
| 13 | licorice × brinzolamide/timolol (`intval_0041`) | intval | Under-warning (FN) | high → medium | C1 | R1 |
| 14 | licorice × brinzolamide (`intval_0046`) | intval | Under-warning (FN) | high → medium | C1 | R1 |
| 15 | licorice × brinzolamide/brimonidine (`intval_0047`) | intval | Under-warning (FN) | high → medium | C1 | R1 |
| 16 | amaranth greens × acetazolamide (`intval_0051`) | intval | Under-warning (FN) | high → medium | C4 | R3 |
| 17 | beetroot × brinzolamide (`intval_0053`) | intval | Under-warning (FN) | high → medium | C4 | R3 |
| 18 | spinach × brinzolamide/brimonidine (`intval_0058`) | intval | Under-warning (FN) | high → medium | C4 | R3 |
| 19 | amaranth greens × brinzolamide/brimonidine (`intval_0060`) | intval | Under-warning (FN) | high → medium | C4 | R3 |
| 20 | spinach × methazolamide (`intval_0063`) | intval | Under-warning (FN) | high → medium | C4 | R3 |
| 21 | amaranth greens × brinzolamide/timolol (`intval_0064`) | intval | Under-warning (FN) | high → medium | C4 | R3 |
| 22 | celery × brimonidine (`intval_0086`) | intval | Under-warning (FN) | medium → low | C1 | R1 |
| 23 | grapefruit × tacrolimus (`intval_0107`) | intval | Over-warning (FP) | medium → high | C2 | R2 |
| 24 | grapefruit × cyclosporine (`intval_0110`) | intval | Over-warning (FP) | medium → high | C2 | R2 |
| 25 | strong tea × acetazolamide (`intval_0112`) | intval | Over-warning (FP) | low → medium | C5 | R4 |
| 26 | black tea × acetazolamide (`intval_0113`) | intval | Over-warning (FP) | low → medium | C5 | R4 |
| 27 | green tea × methazolamide (`intval_0114`) | intval | Over-warning (FP) | low → medium | C5 | R4 |
| 28 | green tea × acetazolamide (`intval_0115`) | intval | Over-warning (FP) | low → medium | C5 | R4 |
| 29 | black tea × methazolamide (`intval_0116`) | intval | Over-warning (FP) | low → medium | C5 | R4 |
| 30 | strong tea × methazolamide (`intval_0117`) | intval | Over-warning (FP) | low → medium | C5 | R4 |

30 case-level discordant items: 29 on the internal consistency test and one on the external series (§3.1, §3.8). Item identifiers refer to the deposited prediction files. FN, false negative (under-warning); FP, false positive (over-warning). Root cause → remediation: C1 arbiter downgrade → R1, a downgrade floor for catalogue-backed MEDIUM verdicts and arbiter-prompt review (future work, §3.8); C2 arbiter upgrade → R2, arbiter-corridor and prompt review with a severity-alignment review of the rule family; C3 reference artefact, an unstated diabetes escalation, and C4 the same for renal impairment → R3, state the factor in the stem and the structured input, or reset the reference; C5 reference artefact, the caffeine rule (MEDIUM) co-fires where the reference takes the tannin rule (LOW) alone → R4, set the reference to the highest grade among co-firing rules. The rule layer alone is deterministic (Table 4).
