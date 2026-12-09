# -*- coding: utf-8 -*-
"""Writer fix-up: make the EN section files agree with the v2.4 frozen artefacts."""
from pathlib import Path

P = Path("outputs/paper")


def patch(name: str, pairs: list[tuple[str, str]]) -> None:
    p = P / name
    t = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert old in t, f"{name}: not found -> {old[:70]!r}"
        t = t.replace(old, new, 1)
    p.write_text(t, encoding="utf-8")
    print(f"[ok] {name}")


patch("methods.md", [
    ("classes). Fifteen rules (13 active, 2 reserved) cover pharmacokinetic,",
     "classes). Sixteen rules cover pharmacokinetic,"),
    ("""content-frozen (SHA-256 7d4e9406…); any change triggers a mandatory re-validation and
index rebuild chain.""",
     """content-frozen (SHA-256 a3b5847c…, the v2.3 catalogue snapshot shipped with the code);
any change triggers a mandatory re-validation and index rebuild chain. The knowledge-graph
index was built against the earlier v2.2 rule snapshot (SHA-256 7d4e9406…); the v2.3
catalogue additions are not used by the scored evaluation and are listed as a limitation."""),
])

patch("results.md", [
    ("""Grading performance drops when moving from the consistency test to the external case
series (n = 8): sensitivity −0.316, accuracy −0.298, under-warning +0.328. The failure
root-cause table attributes the external misses to two mechanisms: (i) catalogue gaps —
e.g., turmeric × tacrolimus, where curcumin's CYP3A4/P-glycoprotein evidence (PMID
28734960) exists in the registry's mechanism notes but no flag-to-rule path reaches it,
so the rule engine cannot fire; and (ii) scale — eight items give wide confidence
intervals, which we report rather than hide.""",
     """Grading performance drops modestly when moving from the consistency test to the external
case series. At v2.2, when the series held only eight cases, the gaps were sensitivity
−0.316, accuracy −0.298 and under-warning +0.328. After the series was expanded to 31
cases (five independent runs, pooled n = 155), the conformance-to-transfer gaps narrow to
sensitivity −0.047, exact accuracy −0.058 and under-warning +0.088 (Figure 2c): the v2.2
figure was dominated by one catalogue gap rather than by a systematic transfer failure.
The failure root-cause table attributes the external misses to two mechanisms:
(i) catalogue gaps — e.g., turmeric × tacrolimus, where curcumin's CYP3A4/P-glycoprotein
evidence (PMID 28734960) exists in the registry's mechanism notes but no flag-to-rule path
reaches it, so the rule engine cannot fire; and (ii) scale — eight items gave wide
confidence intervals at v2.2, which is why the series was expanded to 31 cases and the
remaining width is reported rather than hidden."""),
    ("""so the rule engine cannot fire; and (ii) scale""",
     """so the rule engine cannot fire; and (ii) scale"""),
])

# --- Figure 5 reference in 3.8 (after the baseline failure-mode paragraph)
p = P / "results.md"
t = p.read_text(encoding="utf-8")
anchor = "The pattern of baseline failures is diagnostic."
assert anchor in t, "anchor for figure 5 insertion not found"
t = t.replace(
    anchor,
    "Figure 5 shows the same contrast as a level composition: the full system never "
    "emits UNKNOWN and never raises a false HIGH, direct LLM answering spends 82/155 "
    "predictions on LOW, graph retrieval abstains on 66/155 and naive chunk retrieval "
    "on 122/155.\n\n" + anchor,
    1)
p.write_text(t, encoding="utf-8")
print("[ok] results.md (+Figure 5 reference)")
