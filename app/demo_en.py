# -*- coding: utf-8 -*-
"""English screening-report page used for Figure 2 (Streamlit, read-only frozen case).

File stem is figure6_worked_example; the display number follows first citation.

Layout (the author's choice, 2026-12-13): a white page with hairline rules, a four-cell
query strip, the verdict with four counters, the rule and the arbiter side by side, and the
evidence table. One sans-serif (Arial). Letter case is uniform: labels and running text are
sentence case, and only identifiers keep their own form (grades HIGH/MEDIUM/LOW, EV1-EV5,
PMID, CNKI, LLM, KG).

The page is PAGE_PX CSS px wide and prints 172.5 mm wide in the figure, so 16 px prints at
5.6 pt.

Run:      streamlit run app/demo_en.py --server.headless true --server.port 8507
Rebuild:  python scripts/capture_demo_ui.py --render
"""
from __future__ import annotations

import json
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]

PAGE_PX = 1400  # keep in step with scripts/capture_demo_ui.py

# outputs/inscope31_full_multirun.jsonl, case inscope_10994537 seed 42: kg_evidence_count.
# The demo record lists the five chunks but not which layer returned them.
KG_EVIDENCE_COUNT = 2

# English renderings of the rule's fields in configs/rules.yaml (ginkgo_anticoag_bleeding).
RECOMMENDATION = ("Bleeding risk — avoid ginkgo preparations during anticoagulant therapy; "
                  "stop 2 weeks before surgery.")
RATIONALE = ("Ginkgolides are platelet-activating-factor antagonists with antiplatelet "
             "activity; combining them with anticoagulants adds bleeding risk.")
RULE_TITLE = "Ginkgo — anticoagulant bleeding"
FOOD_ALIAS = "yinxingye"            # registry alias of Ginkgo biloba
DRUG_CLASS = "vitamin K antagonist"
CNKI_TITLE = ("Chinese-language case reports of herb and supplement potentiation of "
              "warfarin")


def ev_id(entry: dict) -> str:
    i = entry.get("id", "")
    if i.startswith("pmid_"):
        return "PMID " + i[5:]
    if i.startswith("cnki"):
        return "CNKI"
    return i


def ev_title(entry: dict) -> str:
    """The CNKI record is a Chinese bibliographic entry; the page shows its English rendering."""
    return CNKI_TITLE if entry.get("id", "").startswith("cnki") else entry["title"]


STYLE = """
#report { width: @@W@@px; box-sizing: border-box; padding: 59px 0 44px; background: #FFFFFF;
  color: #161616; font-family: Arial, 'Helvetica Neue', Helvetica, sans-serif;
  font-size: 16px; line-height: 1.45; --ink: #161616; --muted: #625D55; --hair: #DCD8CF;
  --high: #9B2C2C; }
#report * { font-family: inherit; }
#report .wrap { width: 1020px; margin: 0 auto; }
#report .kicker { font-size: 12px; line-height: 1.35; color: var(--muted); }
#report h1 { margin: 22px 0 18px; padding: 0; font-size: 44px; line-height: 1.1;
  font-weight: 700; letter-spacing: -0.01em; color: var(--ink); }
#report .sub { font-size: 14px; line-height: 1.6; color: var(--muted); }
#report .query { display: grid; grid-template-columns: 315px 315px 194px 1fr; margin-top: 32px;
  border: 1px solid var(--hair); }
#report .query .cell { padding: 8px 10px 9px 0; }
#report .query .cell + .cell { border-left: 1px solid var(--hair); }
#report .k { font-size: 12px; line-height: 1.35; color: var(--muted); }
#report .v { margin-top: 3.5px; }
#report .hero { display: grid; grid-template-columns: 537.5px 1fr; column-gap: 17px;
  margin-top: 26px; border-top: 1px solid var(--hair); padding: 22px 0 30px; }
#report .level { margin: 0; font-size: 55px; line-height: 1.1; font-weight: 700;
  color: var(--high); }
#report .rec { max-width: 520px; margin-top: 3.5px; font-size: 14px; line-height: 1.7; }
#report .stats { display: grid; grid-template-columns: 228px 1fr; row-gap: 14px;
  margin-top: 3px; padding-left: 33.5px; }
#report .stats .v { margin-top: -3px; font-size: 23px; line-height: 1.25; font-weight: 700; }
#report .pair { display: grid; grid-template-columns: 537.5px 1fr; column-gap: 17px; }
#report .pair .col { border-top: 1px solid var(--hair); padding-top: 13px; }
#report .t { margin: 15px 0 0; font-size: 18px; line-height: 1.4; font-weight: 700; }
#report .meta { margin-top: 20.5px; font-size: 14px; line-height: 1.6; }
#report .note { margin-top: 4.5px; font-size: 13px; line-height: 1.55; color: var(--muted); }
#report code { padding: 0 2px 1px; font-family: Consolas, 'Courier New', monospace;
  font-size: 0.86em; color: #2F4F5F; background: none; }
#report .chain { margin-top: 35px; }
#report table { width: 100%; margin-top: 8px; border-collapse: collapse; }
#report th, #report td { padding: 0 10px; text-align: left; vertical-align: middle; }
#report th { height: 28px; font-size: 12px; line-height: 1.35; font-weight: 400;
  color: var(--muted); border-bottom: 1.5px solid var(--ink); }
#report th + th, #report td + td { border-left: 1px solid var(--hair); }
#report td { height: 41.2px; font-size: 14px; border-bottom: 1px solid var(--hair); }
#report .id { width: 95px; font-size: 12px; color: var(--muted); white-space: nowrap; }
#report .num { width: 37px; }
#report .lv { width: 40px; }
#report td.num { font-weight: 700; }
#report .badge { display: inline-block; width: 22px; line-height: 20px; text-align: center;
  border: 1px solid var(--hair); font-size: 11px; font-weight: 700; }
#report .foot { margin-top: 42px; border-top: 1px solid var(--hair); padding-top: 12px;
  font-size: 12.5px; line-height: 1.5; color: var(--muted); }
/* the page owns its own ground: white out to the edge, no Streamlit gutter or toolbar */
html, body, [data-testid="stAppViewContainer"] { background: #FFFFFF; }
.block-container { padding: 0 !important; max-width: none !important; }
[data-testid="stAppViewContainer"] > .main { padding-top: 0; }
[data-testid="stHeader"] { display: none !important; }
[data-testid="stElementContainer"], [data-testid="stMarkdownContainer"] { margin: 0; }
::-webkit-scrollbar { display: none; }
[data-testid="stAppDeployButton"], [data-testid="stToolbar"], #MainMenu, footer
  { display: none !important; }
""".replace("@@W@@", str(PAGE_PX))  # plain replace: the sheet holds % and braces of its own


def build_report_html(ex: dict) -> str:
    """Return the whole report page (style + body) as one HTML string."""
    level = ex["final_level"].upper()
    rule = ex["rule"]
    rows = "".join(
        f"<tr><td class='num'>EV{i}</td><td class='lv'><span class='badge'>{e['level']}</span></td>"
        f"<td>{ev_title(e)}</td><td class='id'>{ev_id(e)}</td></tr>"
        for i, e in enumerate(ex["evidence"], 1)
    )
    factors = ", ".join(ex["factors"]) or "none"
    body = f"""
<div id="report"><div class="wrap">
  <div class="kicker">Screening report · demonstration case</div>
  <h1>Mingmu</h1>
  <div class="sub">Food–drug interaction screening in glaucoma pharmacotherapy · frozen evaluation run</div>

  <div class="query">
    <div class="cell"><div class="k">Food or herb</div><div class="v">{ex['food']} · {FOOD_ALIAS}</div></div>
    <div class="cell"><div class="k">Ophthalmic drug</div><div class="v">{ex['drug']} · {DRUG_CLASS}</div></div>
    <div class="cell"><div class="k">Patient factors</div><div class="v">{factors}</div></div>
    <div class="cell"><div class="k">Scope</div><div class="v">in registry</div></div>
  </div>

  <div class="hero">
    <div>
      <div class="k">Final risk level</div>
      <div class="level">{level}</div>
      <div class="rec">{RECOMMENDATION}</div>
    </div>
    <div class="stats">
      <div><div class="k">Confidence</div><div class="v">{ex['confidence']:.3f}</div></div>
      <div><div class="k">Rules fired</div><div class="v">1</div></div>
      <div><div class="k">Evidence chunks</div><div class="v">{len(ex['evidence'])}</div></div>
      <div><div class="k">From knowledge graph</div><div class="v">{KG_EVIDENCE_COUNT}</div></div>
    </div>
  </div>

  <div class="pair">
    <div class="col">
      <div class="k">Rule that owns the grade</div>
      <div class="t">{RULE_TITLE}</div>
      <div class="meta">Rule identifier: <code>{rule['rule_id']}</code> · baseline severity
        {rule['level']} · class {rule['class'].replace('_', ' ')}</div>
      <div class="note">{RATIONALE}</div>
    </div>
    <div class="col">
      <div class="k">LLM arbiter · bounded review</div>
      <div class="t">{rule['level']} → {level}</div>
      <div class="meta">One-grade revision only; it cannot recompute the rule grade or downgrade
        a patient-factor-backed HIGH.</div>
      <div class="note">Upgrade in {ex['runs_upgraded']} of {ex['runs_total']} runs (seed {ex['seed']}
        shown). Rule-only output: {rule['level']}.</div>
    </div>
  </div>

  <div class="k chain">Evidence chain</div>
  <table>
    <thead><tr><th class="num">#</th><th class="lv">Level</th><th>Source</th><th class="id">ID</th></tr></thead>
    <tbody>{rows}</tbody>
  </table>

  <div class="foot">Reference level: {ex['reference'].upper()} · literature case PMID {ex['pmid']}
    · frozen full-system run (seed {ex['seed']}). Research prototype only; not a clinical decision.</div>
</div></div>
"""
    return "<style>" + STYLE + "</style>" + body


EX = json.loads((ROOT / "demo/ginkgo_warfarin_example.json").read_text(encoding="utf-8"))

st.set_page_config(page_title="Mingmu — screening report", layout="wide",
                   initial_sidebar_state="collapsed")
st.markdown(build_report_html(EX), unsafe_allow_html=True)
