# LOCAL OVERRIDE of medical-agent-writer/scripts/build_figures.py (comments only).
# Only difference: a panel may declare its own `csv_path`, so one figure contract can
# carry several data grains (per-seed rows, confusion matrix, gap table) without
# polluting the scatter/forest panels. Styling core is unchanged.
# Run: python scripts/build_figures_local.py --project-root . --only figure2_performance,figure5_failure_modes
#!/usr/bin/env python
"""Writer Phase 7_6: render final publication figures from contracts.

For each outputs/figures/contracts/figure{N}_*.yaml:
  1. Load + validate the contract against figure_contract.schema.json
  2. Verify the matching source_data CSV exists and is non-empty
  3. Apply the contract's style theme (nature-figure rcParams ported locally
     into figure_style.py — no runtime dependency on the nature-figure skill)
  4. Render panels by archetype + plot_type via figure_style helpers
  5. Export SVG + PDF + TIFF + PNG to outputs/figures/figure{N}_*.{ext}

This is the AUTHORITATIVE figure renderer for the family. The
executor/render_figures.py script produces only low-DPI PNG previews for
phase5/6 debugging — final figures always come from here.

Usage:
    python build_figures.py --project-root <path>
    python build_figures.py --project-root <path> --only figure2,figure3

Prerequisites:
  - Executor phase5 complete (source_data CSVs populated)
  - Planner phase4 complete (figure contracts emitted)
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Allow `import figure_style` — resolve the skill's shared rendering core.
SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_SCRIPTS = Path(
    r"C:\Users\Administrator\.dsh\skills\medical-agent-writer\scripts")
for candidate in (SCRIPT_DIR, SKILL_SCRIPTS):
    if candidate.exists() and str(candidate) not in sys.path:
        sys.path.insert(0, str(candidate))

import figure_style as fs  # type: ignore  # noqa: E402
import figstyle_mm as mm  # type: ignore  # noqa: E402  (project palette, mingmu-2)

# Planner owns the figure_contract schema; resolve it relative to the family root.
PLANNER_SCHEMA = (SKILL_SCRIPTS.parent.parent
                  / "medical-agent-planner" / "references"
                  / "figure_contract.schema.json")


def render_one(contract_path: Path, project_root: Path) -> tuple[bool, list[str]]:
    """Render a single figure from its contract. Returns (ok, messages)."""
    import matplotlib
    matplotlib.use("Agg")  # headless
    import matplotlib.pyplot as plt  # noqa: F401  (ensures backend init)

    messages: list[str] = []
    contract_name = contract_path.stem

    # 1. Load + validate contract.
    try:
        contract = fs.load_contract(contract_path, PLANNER_SCHEMA)
    except Exception as e:
        return (False, [f"{contract_name}: cannot load contract: {e}"])

    figure_id = contract.get("figure_id", contract_name)
    theme = fs.theme_of(contract)
    backend = fs.backend_of(contract)

    # Backend lock: if locked and value != python, we cannot render (this engine
    # is Python-only). Stop-and-report rather than silently producing wrong output.
    if backend["value"] != "python":
        if backend["lock"]:
            return (False, [
                f"{contract_name}: backend={backend['value']!r} is locked, "
                f"but this renderer is Python-only. "
                f"Either change the contract backend to python, set backend.lock=false, "
                f"or render manually via the nature-figure skill's R path."
            ])
        messages.append(f"{contract_name}: backend={backend['value']} "
                        f"unlocked — rendering with Python as fallback")

    # 2. Verify source_data CSV.
    sd = contract.get("source_data") or {}
    csv_rel = sd.get("csv_path")
    if not csv_rel:
        return (False, [f"{contract_name}: source_data.csv_path missing in contract"])
    csv_path = project_root / csv_rel
    if not csv_path.exists():
        return (False, [f"{contract_name}: source_data CSV missing: {csv_rel}"])
    try:
        data = fs.load_source_data(csv_path)
    except Exception as e:
        return (False, [f"{contract_name}: cannot read CSV: {e}"])
    if not data or all(not v for v in data.values()):
        return (False, [f"{contract_name}: source_data CSV is empty"])

    # 3. Apply theme.
    export = contract.get("export") or {}
    font_size = (contract.get("style") or {}).get("font_size_pt", 7)
    axes_lw = (contract.get("style") or {}).get("axes_linewidth", 0.8)
    fs.apply_publication_style(font_size=font_size, axes_linewidth=axes_lw)

    # 4. Compute figure dimensions.
    dims_mm = export.get("dimensions_mm", [180, 140])
    w_in = fs.mm_to_inch(dims_mm[0])
    h_in = fs.mm_to_inch(dims_mm[1])

    panels = contract.get("panels") or []
    if not panels:
        return (False, [f"{contract_name}: no panels declared in contract"])

    # 5. Lay out panels by archetype.
    archetype = contract.get("archetype", "quantitative_grid")
    fig = plt.figure(figsize=(w_in, h_in))
    axes_list = _layout_panels(fig, archetype, len(panels))

    # 6. Render each panel by plot_type.
    palette = fs.theme_colors(theme)
    for p_idx, (ax, panel) in enumerate(zip(axes_list, panels)):
        # panels may pull edge lists from a second CSV (e.g. network panels)
        edges_rel = panel.get("edges_from")
        if edges_rel:
            edges_path = project_root / edges_rel
            if edges_path.exists():
                try:
                    panel["_edges_data"] = fs.load_source_data(edges_path)
                except Exception:
                    pass
        panel_data = data
        csv_rel = panel.get("csv_path")
        if csv_rel:
            csv_path = project_root / csv_rel
            if csv_path.exists():
                try:
                    panel_data = fs.load_source_data(csv_path)
                except Exception as exc:  # noqa: BLE001
                    messages.append(f"{contract_name}: panel csv unreadable {csv_rel}: {exc}")
            else:
                messages.append(f"{contract_name}: WARNING panel csv missing {csv_rel}")
        _render_panel(ax, panel, panel_data, palette)
        # 面板标识 + 契约标题（视觉验收 F2 整改：面板须可映射到所述指标）
        badge = f"({chr(ord('A') + p_idx)})"
        p_title = (panel.get("title") or "").strip()
        ax.set_title(f"{badge} {p_title}".strip(), fontsize=9, loc="left", fontweight="bold")

    fig.tight_layout(pad=0.5)

    # 7. Export.
    dpi = export.get("dpi", 600)
    formats = export.get("formats", ["svg", "pdf", "tiff", "png"])
    out_dir = project_root / "outputs" / "figures"
    out_base = out_dir / figure_id
    saved = fs.save_pub_figure(fig, out_base, formats=formats, dpi=dpi)
    messages.append(f"{contract_name}: emitted {len(saved)} files "
                    f"({', '.join(str(p.suffix).lstrip('.') for p in saved)})")

    # 8. Verify export (defensive — catches silent savefig failures).
    ok, missing = fs.validate_export(out_dir, figure_id, formats)
    if not ok:
        messages.append(f"{contract_name}: WARNING missing formats after save: {missing}")

    return (True, messages)


def _layout_panels(fig, archetype: str, n_panels: int):
    """Return a list of Axes laid out for the archetype.

    quantitative_grid       → 2×2 grid (or single row if n_panels ≤ 2)
    schematic_led_composite → left big + right stack of (n-1)
    image_plate_plus_quant  → top wide + bottom row of (n-1)
    """
    import math

    if archetype == "schematic_led_composite":
        if n_panels == 1:
            return [fig.add_subplot(111)]
        gs = fig.add_gridspec(n_panels - 1, 2, width_ratios=[3, 2])
        axes = [fig.add_subplot(gs[:, 0])]  # hero spans all rows on left
        for i in range(n_panels - 1):
            axes.append(fig.add_subplot(gs[i, 1]))
        return axes[:n_panels]

    if archetype == "image_plate_plus_quant":
        if n_panels == 1:
            return [fig.add_subplot(111)]
        gs = fig.add_gridspec(2, max(n_panels - 1, 1), height_ratios=[3, 2])
        axes = [fig.add_subplot(gs[0, :])]  # plate spans all bottom cols
        for i in range(n_panels - 1):
            axes.append(fig.add_subplot(gs[1, i]))
        return axes[:n_panels]

    # default: quantitative_grid
    if n_panels == 1:
        return [fig.add_subplot(111)]
    if n_panels == 2:
        return [fig.add_subplot(121), fig.add_subplot(122)]
    ncols = 2
    nrows = math.ceil(n_panels / ncols)
    return [fig.add_subplot(nrows, ncols, i + 1) for i in range(n_panels)]


_PANEL_LABELS = "abcdefghijklmnopqrstuvwxyz"


def _placeholder(ax, panel_id: str, note: str):
    """Clean placeholder card for panels without renderable data.

    Turns the axes off (no naked 0-1 ticks) so the panel reads as an
    intentional "data pending" card, not a broken chart. Panel title (set by
    the caller) stays visible. Note text is wrapped so long messages don't
    overflow into neighbouring panels.
    """
    import textwrap
    ax.axis("off")
    wrapped = "\n".join(textwrap.wrap(f"[{panel_id}: {note}]", width=42))
    ax.text(0.5, 0.5, wrapped,
            transform=ax.transAxes, ha="center", va="center",
            fontsize=5, color=fs.PALETTE["neutral_mid"])


def _render_panel(ax, panel: dict, data: dict, palette: list[str]):
    """Dispatch a single panel by its plot_type.

    For unknown plot_types the axes is left blank with a placeholder note — the
    contract carries the full spec, so a human or downstream tool can fill it in.
    """
    import numpy as np  # noqa: F401  (used inside helpers, ensure importable)

    plot_type = (panel.get("plot_type") or "").lower()
    panel_id = panel.get("id", "")

    # 高级图版：图内不嵌标题（描述由正文图注承担）

    if plot_type == "grouped_bar":
        x_axis = panel.get("x_axis", "")
        groups = panel.get("groups") or []
        cat_col = _find_column(data, x_axis) or _first_non_numeric_col(data)
        if cat_col is None:
            _placeholder(ax, panel_id, "no category col")
            return
        categories = list(data[cat_col])
        if groups:
            series_cols = [_find_column(data, g) for g in groups]
            missing = [g for g, c in zip(groups, series_cols) if c is None]
            if missing:
                _placeholder(ax, panel_id,
                             f"group col(s) missing from source_data: "
                             f"{', '.join(missing)}")
                return
        else:
            series_cols = [c for c in data if c != cat_col
                           and all(isinstance(v, (int, float))
                                   for v in data[c][:5] if v != "")]
        series = [list(data[c]) for c in series_cols]
        # 本地移植：合约可指定每系列颜色与数值标签（annotate）
        fs.make_grouped_bar(ax, categories, series, series_cols,
                            ylabel=panel.get("y_axis", ""),
                            colors=panel.get("colors") or palette[:len(series_cols)],
                            annotate=panel.get("annotate", False))
        return

    if plot_type == "forest":
        method_col = _find_column(data, "method") or _first_non_numeric_col(data)
        est_col = (_find_column(data, "estimate")
                   or _find_column(data, "sensitivity"))
        lo_col = (_find_column(data, "ci_low")
                  or _find_column(data, "sensitivity_low"))
        hi_col = (_find_column(data, "ci_high")
                  or _find_column(data, "sensitivity_high"))
        if not (method_col and est_col):
            _placeholder(ax, panel_id, "missing forest cols")
            return

        rows = [(str(lab), float(est))
                for lab, est in zip(data[method_col], data[est_col])
                if est != ""]

        # Composite label with dataset when a dataset column exists, then
        # aggregate duplicate labels (per-seed rows) to mean ± SD — a forest
        # of raw per-seed rows duplicates every tick label and is unreadable.
        ds_col = _find_column(data, "dataset")
        if ds_col and ds_col != method_col:
            ds_vals = [str(v) for v in data[ds_col]]
            rows = [(f"{lab} · {ds}", est)
                    for (lab, est), ds in zip(rows, ds_vals)]
        agg: dict[str, list[float]] = {}
        order: list[str] = []
        for lab, est in rows:
            if lab not in agg:
                agg[lab] = []
                order.append(lab)
            agg[lab].append(est)
        aggregated = len(order) < len(rows)
        if aggregated:
            import statistics
            labels_out, mids, los, his = [], [], [], []
            for lab in order:
                vals = agg[lab]
                mean = statistics.fmean(vals)
                sd = statistics.pstdev(vals) if len(vals) > 1 else 0.0
                labels_out.append(f"{lab} (n={len(vals)})")
                mids.append(mean)
                los.append(mean - sd)
                his.append(mean + sd)
            labels_f, est_f, lo_f, hi_f = labels_out, mids, los, his
            xlabel = "mean ± SD across runs"
        else:
            labels_f = [lab for lab, _ in rows]
            est_f = [est for _, est in rows]
            lo_f = ([float(v) for v in data[lo_col] if v != ""]
                    if lo_col and lo_col in data else est_f)
            hi_f = ([float(v) for v in data[hi_col] if v != ""]
                    if hi_col and hi_col in data else est_f)
            xlabel = panel.get("x_axis", "")

        # one color per base method (prefix before " · ")
        base_order: list[str] = []
        for lab in labels_f:
            base = lab.split(" · ")[0]
            if base not in base_order:
                base_order.append(base)
        colors_f = [palette[base_order.index(lab.split(" · ")[0]) % len(palette)]
                    for lab in labels_f]

        est_lower = est_col.lower()
        xlim = None
        if "kappa" in est_lower:
            xlim = (-1.0, 1.0)
        elif any(k in est_lower for k in ("sens", "spec", "f1", "acc")):
            xlim = (0.0, 1.0)
        fs.make_forest_plot(ax, labels_f, est_f, lo_f, hi_f,
                            colors=colors_f, ref=None, xlabel=xlabel,
                            xlim=xlim)
        return

    if plot_type == "heatmap":
        rows_col = panel.get("rows")
        cols_col = panel.get("cols")
        cells_col = panel.get("cells", "proportion")
        if rows_col and cols_col and cells_col in data:
            _ord = {"high": 0, "medium": 1, "low": 2, "unknown": 3, "error": 4}

            def _order_levels(vals):
                vals = set(vals)
                if all(str(v).strip().lower() in _ord for v in vals):
                    return sorted(vals, key=lambda v: _ord[str(v).strip().lower()])
                return sorted(vals)

            row_labels = _order_levels(data[rows_col])
            col_labels = _order_levels(data[cols_col])
            mat = [[0.0] * len(col_labels) for _ in row_labels]
            r_idx = {r: i for i, r in enumerate(row_labels)}
            c_idx = {c: j for j, c in enumerate(col_labels)}
            for r, c, v in zip(data[rows_col], data[cols_col], data[cells_col]):
                if r in r_idx and c in c_idx:
                    mat[r_idx[r]][c_idx[c]] = float(v) if v != "" else 0
            fs.make_heatmap(ax, mat, x_labels=col_labels, y_labels=row_labels,
                            cbar_label=cells_col)
        else:
            _placeholder(ax, panel_id, "missing heatmap cols")
        return

    if plot_type == "scatter":
        x_col = _find_column(data, panel.get("x_axis", ""))
        y_col = _find_column(data, panel.get("y_axis", ""))
        if not (x_col and y_col):
            _placeholder(ax, panel_id, "missing scatter cols")
            return
        color_col = _find_column(data, panel.get("color", ""))
        colors = None
        color_map = {}
        if color_col:
            unique = sorted(set(data[color_col]))
            color_map = {u: palette[i % len(palette)] for i, u in enumerate(unique)}
            colors = [color_map[v] for v in data[color_col]]
        fs.make_scatter(ax, data[x_col], data[y_col], color=colors,
                        xlabel=panel.get("x_axis"), ylabel=panel.get("y_axis"),
                        reference_line=panel.get("reference_line"))
        # 本地移植：颜色图例 + 点注释（合约 labels 列指定每点标签列）
        if color_map:
            from matplotlib.lines import Line2D
            handles = [Line2D([], [], marker="o", linestyle="", color=c, label=u,
                              markeredgecolor="#333", markersize=5)
                       for u, c in sorted(color_map.items())]
            ax.legend(handles=handles, fontsize=5, frameon=False, loc="center right",
                      handletextpad=0.25, labelspacing=0.25, borderaxespad=0.2)
        lab_col = _find_column(data, panel.get("labels", "")) or _find_column(data, "criteria")
        if lab_col:
            for xi, yi, lab in zip(data[x_col], data[y_col], data[lab_col]):
                if str(xi).strip() and str(yi).strip():
                    ax.annotate(str(lab), (float(xi), float(yi)),
                                textcoords="offset points", xytext=(5, 4),
                                fontsize=4.5, color=fs.PALETTE["neutral_dark"])
        return

    # aliases used by some contracts
    if plot_type == "bar_horizontal":
        plot_type = "horizontal_bar"
    elif plot_type == "stacked_bar_horizontal":
        plot_type = "stacked_bar"

    if plot_type == "horizontal_bar":
        y_col = _find_column(data, panel.get("y_axis", "")) \
            or _first_non_numeric_col(data)
        x_col = _find_column(data, panel.get("x_axis", ""))
        if y_col is None:
            _placeholder(ax, panel_id, "missing horizontal_bar cols")
            return
        # x may need deriving (e.g. "rule_score (severity weight)" from a
        # severity column): map common severity vocab to ordinal weights.
        derived = False
        if x_col is None:
            sev_col = _find_column(data, "severity")
            if sev_col and any(k in panel.get("x_axis", "").lower()
                               for k in ("score", "weight")):
                sev_weight = {"high": 3.0, "medium": 2.0, "low": 1.0,
                              "unknown": 0.0}
                data = dict(data)
                data["_derived_score"] = [
                    sev_weight.get(str(v).strip().lower(), 0.0)
                    for v in data[sev_col]]
                x_col = "_derived_score"
                derived = True
            else:
                _placeholder(ax, panel_id, "missing horizontal_bar value col")
                return
        pairs = [(str(y), float(x)) for y, x in zip(data[y_col], data[x_col])
                 if str(y).strip() != "" and x != ""]
        if not pairs:
            _placeholder(ax, panel_id, "no horizontal_bar rows")
            return
        import numpy as np
        ys = [p[0] for p in pairs]
        xs = [p[1] for p in pairs]
        color_col = _find_column(data, panel.get("color", ""))
        sev_color = mm.SEVERITY
        bar_colors = None
        if color_col:
            keys = [str(v).strip().lower() for v in data[color_col][:len(xs)]]
            if all(k in sev_color for k in keys):
                bar_colors = [sev_color[k] for k in keys]
        y_pos = np.arange(len(ys))[::-1]
        ax.barh(y_pos, xs, height=0.6,
                color=bar_colors or palette[0],
                edgecolor="black", linewidth=0.5)
        ax.set_yticks(y_pos)
        ax.set_yticklabels(ys, fontsize=5)
        ax.set_xlabel("severity weight (high=3, medium=2, low=1)"
                      if derived else panel.get("x_axis", ""))
        ax.set_ylabel("")
        return

    if plot_type == "stacked_bar":
        # stacked horizontal bar: rows = case/phase groups, segments = stacks
        # (contract `stacks` are category VALUES of a layer-like column).
        value_col = (_find_column(data, panel.get("x_axis", ""))
                     or _find_column(data, "duration_ms"))
        group_col = _find_column(data, "layer") or _find_column(data, "phase")
        case_col = _find_column(data, "case_id") or _first_non_numeric_col(data)
        stack_vals = panel.get("stacks") or []
        if not (value_col and group_col and case_col):
            _placeholder(ax, panel_id, "missing stacked_bar cols")
            return
        import numpy as np
        cases: list[str] = []
        sums: dict[str, dict[str, float]] = {}
        for case, grp, val in zip(data[case_col], data[group_col],
                                  data[value_col]):
            if val == "":
                continue
            case_s, grp_s = str(case), str(grp)
            if case_s not in sums:
                sums[case_s] = {}
                cases.append(case_s)
            sums[case_s][grp_s] = sums[case_s].get(grp_s, 0.0) + float(val)
        if not cases:
            _placeholder(ax, panel_id, "no stacked_bar rows")
            return
        seg_order = ([s for s in stack_vals
                      if any(s in sums[c] for c in cases)]
                     or sorted({g for c in cases for g in sums[c]}))
        y_pos = np.arange(len(cases))[::-1]
        left = np.zeros(len(cases))
        for i, seg in enumerate(seg_order):
            widths = np.array([sums[c].get(seg, 0.0) for c in cases])
            ax.barh(y_pos, widths, left=left, height=0.6,
                    color=(panel.get("colors") or {}).get(seg) or palette[i % len(palette)], label=seg,
                    edgecolor="black", linewidth=0.4)
            left += widths
        ax.set_yticks(y_pos)
        ax.set_yticklabels(cases, fontsize=5)
        ax.set_xlabel(panel.get("x_axis", "") or value_col)
        ax.set_ylabel("")
        ax.legend(fontsize=5, frameon=False, ncol=4, loc="upper center",
                  bbox_to_anchor=(0.5, -0.16), handletextpad=0.3,
                  columnspacing=1.0)
        return

    if plot_type == "network":
        edges = panel.get("_edges_data") or data
        src_col = _find_column(edges, "source") or _first_non_numeric_col(edges)
        tgt_col = _find_column(edges, "target")
        if not (src_col and tgt_col):
            _placeholder(ax, panel_id, "missing network edge cols")
            return
        import numpy as np
        weights = edges.get("weight") or [1.0] * len(edges[src_col])
        triples = [(str(s), str(t), float(w) if w != "" else 1.0)
                   for s, t, w in zip(edges[src_col], edges[tgt_col], weights)
                   if str(s).strip() and str(t).strip()]
        nodes: list[str] = []
        for s, t, _ in triples:
            for n in (s, t):
                if n not in nodes:
                    nodes.append(n)
        if not nodes:
            _placeholder(ax, panel_id, "no network edges")
            return
        # deterministic circular layout (no networkx dependency)
        ang = np.linspace(0, 2 * np.pi, len(nodes), endpoint=False)
        pos = {n: (np.cos(a), np.sin(a)) for n, a in zip(nodes, ang)}
        w_min = min((w for _, _, w in triples), default=1.0)
        w_max = max((w for _, _, w in triples), default=1.0)
        for s, t, w in triples:
            if s not in pos or t not in pos:
                continue
            frac = (w - w_min) / (w_max - w_min) if w_max > w_min else 0.5
            (x1, y1), (x2, y2) = pos[s], pos[t]
            ax.plot([x1, x2], [y1, y2], color=mm.LINE_NEUTRAL,
                    lw=0.5 + 2.5 * frac, alpha=0.35 + 0.4 * frac,
                    zorder=1, solid_capstyle="round")
        for n, (x, y) in pos.items():
            ax.scatter([x], [y], s=14, color=palette[0],
                       edgecolors="black", linewidths=0.3, zorder=2)
            ax.text(x * 1.12, y * 1.12, n, fontsize=4,
                    ha="center", va="center", zorder=3)
        ax.set_xlim(-1.35, 1.35)
        ax.set_ylim(-1.35, 1.35)
        ax.axis("off")
        return

    _placeholder(ax, panel_id,
                 f"plot_type={plot_type!r} not auto-rendered")


def _find_column(data: dict, name_hint: str | None) -> str | None:
    """Find a column whose name contains a hint (case-insensitive, space-agnostic)."""
    if not name_hint:
        return None
    hint = name_hint.lower().replace(" ", "_")
    for col in data:
        if hint in col.lower().replace(" ", "_"):
            return col
    return None


def _first_non_numeric_col(data: dict) -> str | None:
    """Return the first column that looks categorical (mostly non-numeric)."""
    for col, vals in data.items():
        sample = [v for v in vals[:10] if v != ""]
        if not sample:
            continue
        numeric = sum(1 for v in sample if isinstance(v, (int, float)))
        if numeric < len(sample) / 2:
            return col
    return next(iter(data), None)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", required=True, type=Path)
    parser.add_argument("--only", help="Comma-separated figure IDs to render")
    args = parser.parse_args()

    contracts_dir = args.project_root / "outputs" / "figures" / "contracts"
    if not contracts_dir.exists():
        print(f"[phase7_6] missing {contracts_dir}; complete Planner phase4 first")
        return 1

    contracts = sorted(contracts_dir.glob("figure*.yaml"))
    if args.only:
        wanted = set(args.only.split(","))
        contracts = [c for c in contracts if any(w in c.stem for w in wanted)]

    if not contracts:
        print("[phase7_6] no figure contracts found")
        return 1

    ok_count = 0
    fail_count = 0
    failed_names = []
    for c in contracts:
        try:
            ok, messages = render_one(c, args.project_root)
        except OSError as e:
            # 杀软对刚写出的大文件的间歇锁：退避重试一次
            import time as _time
            _time.sleep(3)
            try:
                ok, messages = render_one(c, args.project_root)
            except OSError as e2:
                ok, messages = False, [f"{c.stem}: OSError twice - {e2}"]
        for m in messages:
            tag = "[phase7_6]" if ok else "[phase7_6] FAILED"
            print(f"{tag} {m}")
        if ok:
            ok_count += 1
        else:
            fail_count += 1
            failed_names.append(c.stem)

    print(f"[phase7_6] done: {ok_count} rendered, {fail_count} failed")
    if failed_names:
        print(f"[phase7_6] failed figures: {failed_names} - retry with --only <figure_id>")
    return 0 if fail_count == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
