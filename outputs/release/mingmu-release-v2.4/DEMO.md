# Try Mingmu offline (no API key, no network)

The deterministic rule layer, the registries and the curated evidence store run locally.
Only the LLM arbiter needs a live endpoint; the endpoint serving the frozen runs is not recorded
in the deposited files. The demo therefore reports the rule-level verdict and the retrieved
evidence, and the arbiter's frozen five-run outputs remain in `reviewer_package/predictions/`.

## One-time setup

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
pip install -r requirements-demo.txt
```

## Reproduce the worked example in Figure 2

```bash
# from the repository (or release-package) root
PYTHONUTF8=1 PYTHONPATH=src python scripts/demo_case.py --example
```

Expected: rule `ginkgo_anticoag_bleeding` at MEDIUM, five evidence chunks (EV1–EV5, grades
B/C), frozen arbiter upgrade to HIGH in seed 42 (4/5 runs), confidence 0.283, reference HIGH.

## Try another pair

```bash
PYTHONUTF8=1 PYTHONPATH=src python scripts/demo_case.py --food "Ginkgo biloba" --drug warfarin
PYTHONUTF8=1 PYTHONPATH=src python scripts/demo_case.py --food 甘草 --drug 乙酰唑胺 --factor elderly_65_plus
```

Options: `--factor elderly_65_plus|renal_impairment|long_term_anticoagulation|diabetic`
(repeatable), `--json`, `--list-factors`.

**Note on the release package.** The deposited evidence index is redacted (titles and full
text removed for copyright), so for arbitrary live queries the retrieval ranking and the
confidence value can differ from the full repository. The rule layer, the fired signals and
the scope decision are unchanged, and `--example` reproduces the Figure 2 case exactly from
the frozen record.
