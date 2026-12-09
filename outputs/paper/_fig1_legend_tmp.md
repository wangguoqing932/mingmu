---

**Figure 1. A deterministic rule layer owns the grade; retrieval and the LLM are bounded reviewers.**
Architecture of Mingmu, a three-layer decision-support system for food–drug interaction
screening in glaucoma pharmacotherapy. Numbered stages run left to right along the upper
spine; the evidence plane sits beneath it and feeds the arbiter.

Queries enter with a food or herb, an ophthalmic drug and optional patient factors, and are
resolved against 133 food/herb entries and 62 ophthalmic drugs (38 class labels); an
unregistered entity is answered UNKNOWN rather than graded (stage 1). The deterministic rule
engine — 16 rules, 38 verified citations, shipped file SHA-256 9ea0bd41 — owns the grade
(stage 2). Risk-guided retrieval supplies evidence only: an evidence store of 225 curated
chunks weighted A×5 > E×1 and a LightRAG knowledge graph of 1,867 nodes / 2,342 edges built
against the v2.2 rule snapshot, together filling at most two of the five evidence slots
(stage 2a–2b, lower rail). The LLM arbiter may adjust the rule-derived level by at most one
grade, never HIGH to LOW, and a safety floor introduced in system v2.2 blocks any downgrade
of a HIGH verdict reached through patient-factor escalation (stage 3). Every report carries
the final grade, the fired rule IDs, the numbered evidence chunks ([EV1]–[EV5]) and the
recorded arbitration chain (rule level → arbiter level → final level; stage 4).

Statistics: not applicable (schematic). The counts shown (133 foods, 62 drugs, 16 rules,
38 citations, 225 chunks, 1,867 nodes, 2,342 edges) come from the registry and index
artefacts.

Abbreviations: KG, knowledge graph; LLM, large language model; UNKNOWN, the out-of-registry
answer, never reported as LOW; [EVn], evidence chunk n in the report object.

---
