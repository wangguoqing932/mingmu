# 明目（mingmu）

> **Repository state (2026-12-14).** This repository carries the delivered revision snapshot: 16 rules / 41 citations, 103-check revision gate, 68-check numeric audit. The same tree is shipped as the release archive `outputs/submission/UPLOAD_SET/03_Supplementary/mingmu-release-artefacts-2026-12-10.zip`. The reviewer package is in `reviewer_package/`; manuscript sources are in `outputs/paper/`. Figure TIFF exports are excluded from the repository (they are the journal's typesetter copies, supplied in the submission upload set).

**明目 (Mingmu)** — a rule-based decision-support prototype for screening food–drug interactions (FDIs) between foods/herbs and ophthalmic intraocular-pressure-lowering drugs. A deterministic rule layer owns the risk grade, graph retrieval supplies traceable evidence, and an LLM arbiter holds bounded ±1 revision authority. We claim the ophthalmic context and the evaluation design, not first construction of this class of tool.

This project reuses the methodology skeleton of **TongYuan** (FDI screening, *Nutrients* submission) and applies it to a new domain: 药食同源食物及常见风险食物 × 眼科降眼压及相关专科药物 combinations.

## Project Status

**Research prototype; revision prepared 2026-12-14, submission pending author confirmation.** The repository carries the complete pipeline: 16 rules with 41 citations, a 233-vignette internal consistency test, a 115-case out-of-scope rejection layer, 186 label-absence negative controls, and a 31-item external in-registry series (7 published case reports + 24 registry-scope pairs), reported separately. Frozen predictions, scoring code and a SHA-256 manifest are in [`reviewer_package/`](reviewer_package/MANIFEST.md); the manuscript is in `outputs/paper/manuscript.en.md`.

## Quick Navigation

| Document | Purpose |
|---|---|
| [PLAN.md](PLAN.md) | Master execution plan (8 phases, task list, subagent strategy, timeline) |
| `.planner.config.json` | Phase 1 investigation output (input to scaffold) |
| `src/mingmu_agent/` | Core source code: rule engine, retrieval, LLM arbiter, report generation |
| `configs/rules.yaml` | Delivered rule layer (16 rules / 41 citations) |
| `data/seed/` | Entity registries and the redacted evidence index |

## Differentiation from Reference Project

| Dimension | Reference (TongYuan) | This Project |
|---|---|---|
| Entity A | food | 药食同源食物及常见风险食物 |
| Entity B | drug | 眼科降眼压及相关专科药物 |
| Interaction type | FDI | pharmacokinetic, pharmacodynamic, physicochemical, physiological_iop_electrolyte |
| Rules | 15 | 16 rules with 41 citations |
| Data sources | FDA + USDA + LiverTox | 卫健委药食同源目录 (4批106种) [confirmed_public], FDA DailyMed 说明书 [confirmed_public], DrugBank 开放数据 [confirmed_public], PubMed E-utilities (含 NCBI_API_KEY) [confirmed_public_key_available] |
| Target journal | Nutrients | Not yet selected; candidates tracked in `docs/AUDIT_FIX_MASTER.md` |

## Methodology Pipeline

```text
User input (药食同源食物及常见风险食物 + 眼科降眼压及相关专科药物 + patient factors)
  → entity normalization
  → rule-based screening (16 rules)
  → graph-organized evidence retrieval (LightRAG)
  → evidence compression (top-k, char limit)
  → structured safety report
  → expert-review export / evaluation
```

## Setup (conda env per project, Chinese mirrors pre-configured)

The default flow creates a **conda env named after this project** (`mingmu`) and installs all deps there.

```bash
python scripts/setup_environment.py --project-root . --mirror cn
conda activate mingmu
```

This will:
- `conda create -n mingmu python=3.11 -y` if the env doesn't exist (idempotent)
- Install `[dev, llm, lightrag, streamlit]` extras from `pyproject.toml`
- Configure Tsinghua PyPI / TUNA conda / hf-mirror.com mirrors
- Prompt for `DEEPSEEK_API_KEY` (chat) and `ARK_DOUBAO_API_KEY` (火山方舟 embedding) on first run

Alternatives:

```bash
# Different Python version
python scripts/setup_environment.py --project-root . --mirror cn --python 3.12

# Non-interactive (CI / scripted): pre-fill keys in .env first
python scripts/setup_environment.py --project-root . --mirror cn --non-interactive

# Fallback to local .venv if conda is unavailable
python scripts/setup_environment.py --project-root . --mirror cn --env-mode venv
```

Later sessions inside this project can re-discover the env via:

```bash
python C:/Users/heyb1/.claude/skills/medical-agent-planner/scripts/conda_helper.py discover --project-root .
```

## Execution Entry Point

The full development plan is in [PLAN.md](PLAN.md). To regenerate all artifacts from scratch:

```bash
# 1. Build knowledge base
python scripts/build_entity_a_registry.py
python scripts/build_entity_b_registry.py
python scripts/build_evidence_base.py

# 2. Fetch real evidence (needs NCBI + LLM keys in .env)
python scripts/fetch_pubmed.py --max-pairs 40
python scripts/build_real_evidence.py

# 3. Build validation sets + run baselines + evaluate
python scripts/generate_cases.py --target 400
python scripts/run_baselines.py
python scripts/run_multiseed.py --seeds 5
python scripts/evaluate.py

# 4. Generate figures/tables
python scripts/generate_paper_figures.py
python scripts/generate_paper_tables.py
```

## Interactive Demo (Streamlit)

```bash
pip install -e ".[streamlit]"
streamlit run app/streamlit_app.py
```

Then open http://localhost:8501.

> ⚠️ The demo is for clinical decision support only and does not replace clinician or pharmacist judgement.

## Target Output

- Reproducible Python package with ~80% code reuse from TongYuan
- Validated 食物-药物相互作用 (FDI) 可解释筛查：药食同源食物及常见风险食物 × 眼科降眼压药物 screening system (4-phase validation)
- Manuscript submitted to *Journal of Medical Internet Research (IF 3-5 档候选, Phase 3 后可调)* (or fallback journal)

## License

For peer review and academic reproducibility. All data derived from publicly available sources.
