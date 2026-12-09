# 明目（mingmu）

**明目** — A pharmacokinetic, pharmacodynamic, physicochemical, physiological_iop_electrolyte rule-based decision support framework for screening **食物-药物相互作用 (FDI) 可解释筛查：药食同源食物及常见风险食物 × 眼科降眼压药物** in renal_impairment, anticoagulated, diabetic, with a focus on 首创性：首个眼科/青光眼垂直域食物-药物相互作用可解释筛查系统（PubMed 全时段 FDI×眼科系统=0 竞品已验证）；两层验证设计（100+ 文献病例通用泛化 + 题库/专家盲评专域）；每条结论规则+KG+文献三重溯源.

This project reuses the methodology skeleton of **TongYuan** (FDI screening, *Nutrients* submission) and applies it to a new domain: 药食同源食物及常见风险食物 × 眼科降眼压及相关专科药物 combinations.

## Project Status

📋 **In planning.** This project was scaffolded by the `medical-agent-planner` skill. The PLAN.md, README.md, pyproject.toml, schemas, and rule YAML templates are in place; the coding agent should now execute Phase 0 → Phase 8 per [PLAN.md](PLAN.md).

## Quick Navigation

| Document | Purpose |
|---|---|
| [PLAN.md](PLAN.md) | Master execution plan (8 phases, task list, subagent strategy, timeline) |
| `.planner.config.json` | Phase 1 investigation output (input to scaffold) |
| `src/mingmu_agent/` | Core source code (to be migrated from TongYuan) |
| `configs/rules.yaml` | Rule engine configuration (to be authored) |
| `data/seed/` | Knowledge base: entities_a.csv, entities_b.csv, evidence_chunks.jsonl (to be built) |

## Differentiation from Reference Project

| Dimension | Reference (TongYuan) | This Project |
|---|---|---|
| Entity A | food | 药食同源食物及常见风险食物 |
| Entity B | drug | 眼科降眼压及相关专科药物 |
| Interaction type | FDI | pharmacokinetic, pharmacodynamic, physicochemical, physiological_iop_electrolyte |
| Rules | 15 | 12 |
| Data sources | FDA + USDA + LiverTox | 卫健委药食同源目录 (4批106种) [confirmed_public], FDA DailyMed 说明书 [confirmed_public], DrugBank 开放数据 [confirmed_public], PubMed E-utilities (含 NCBI_API_KEY) [confirmed_public_key_available] |
| Target journal | Nutrients | Journal of Medical Internet Research (IF 3-5 档候选, Phase 3 后可调) |

## Methodology Pipeline

```text
User input (药食同源食物及常见风险食物 + 眼科降眼压及相关专科药物 + patient factors)
  → entity normalization
  → rule-based screening (12 rules)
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
