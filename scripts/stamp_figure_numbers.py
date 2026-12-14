# -*- coding: utf-8 -*-
"""Add a "Figure N" stamp to each rendered figure so the image carries its own number.

The reviewer could not map the five uploaded files to their legends because the number
lived only in the filename. This draws the label into the figure canvas and re-exports.

Run from the project root:
    .venv\\Scripts\\python.exe -X utf8 scripts/stamp_figure_numbers.py
"""
from __future__ import annotations

import io
import sys
from pathlib import Path

import matplotlib.image as mpimg
import matplotlib.pyplot as plt

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)

ROOT = Path(".").resolve()
FIGDIR = ROOT / "outputs/figures"
NAMES = {
    1: "figure1_architecture",
    2: "figure2_performance",
    3: "figure3_arbiter_behaviour",
    4: "figure4_evaluation_design",
    5: "figure5_failure_modes",
    6: "figure6_worked_example",
}


def stamp(num: int, stem: str) -> None:
    src = FIGDIR / f"{stem}.png"
    if not src.exists():
        print(f"[skip] {src} missing")
        return
    img = mpimg.imread(src)
    h, w = img.shape[:2]
    dpi = 600
    # Reserve a top band for the badge so it never covers a panel label.
    margin_frac = 0.075
    body_h = h / dpi
    total_h = body_h / (1 - margin_frac)
    fig = plt.figure(figsize=(w / dpi, total_h), dpi=dpi)
    ax = fig.add_axes([0.0, 0.0, 1.0, 1 - margin_frac])
    ax.imshow(img)
    ax.axis("off")
    fig.text(
        0.006, 0.985, f"Figure {num}",
        ha="left", va="top",
        fontsize=6.2, fontweight="bold", color="#1a1a1a",
        bbox=dict(boxstyle="round,pad=0.34", facecolor="white",
                  edgecolor="#8a8a8a", linewidth=0.6, alpha=1.0),
        zorder=10,
    )
    for ext in ("png", "pdf", "tiff", "svg"):
        out = FIGDIR / f"{stem}.{ext}"
        kw: dict = {"dpi": dpi, "facecolor": "white", "bbox_inches": None}
        if ext == "tiff":
            kw["pil_kwargs"] = {"compression": "tiff_lzw"}
        fig.savefig(out, **kw)
    plt.close(fig)
    print(f"[stamped] Figure {num} -> {stem}.{{png,pdf,tiff,svg}}")


def main() -> int:
    wanted = [int(a) for a in sys.argv[1:]] or sorted(NAMES)
    for num in wanted:
        if num not in NAMES:
            print(f"[skip] no figure {num}")
            continue
        stamp(num, NAMES[num])
    print("[stamp] all figures stamped")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
