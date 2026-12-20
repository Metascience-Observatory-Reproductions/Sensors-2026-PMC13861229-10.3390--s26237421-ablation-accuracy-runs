"""Overlay the generated values on Figure 6 of the article PDF.

Left, the figure as published; right, the same figure with
  - every dot that replay.py reproduces circled in red,
  - the generated dot drawn as a black + at the generated x offset and generated accuracy
    (same axis calibrations as extract_figure_points.py, from axes.csv),
  - dots that are not reproduced circled in grey (there are none in Figure 6),
  - each variant labelled with its stream positions and constants.

Writes overlays/figure_6_overlay.png. Needs PyMuPDF, NumPy and matplotlib, and the article PDF in
sources/. Run replay.py first: it writes compare.csv.
"""
import csv
from pathlib import Path

import fitz
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

from replay import TABLE5, TOL, TOL_X  # noqa: E402

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3390--s26237421.pdf"
DOTS = HERE / "Sensors-2026-PMC13861229-10.3390--s26237421-ablation-accuracy-runs.csv"
OUT = HERE / "overlays"
ZOOM = 6  # pixels per pt
PAGE = 28


def main():
    OUT.mkdir(exist_ok=True)
    ax_rows = list(csv.DictReader(open(HERE / "axes.csv")))
    ya = [r for r in ax_rows if r["axis"] == "y"][0]
    xa = [r for r in ax_rows if r["axis"] == "x"][0]
    a, b = float(ya["calib_a"]), float(ya["calib_b"])   # accuracy = a + b * y_pt
    c, u = float(xa["calib_a"]), float(xa["calib_b"])   # x_pt = c + u * category position
    gen = {(r["variant_index"], r["dot"]): r for r in csv.DictReader(open(HERE / "compare.csv"))}
    d = []
    for r in csv.DictReader(open(DOTS)):
        g = gen.get((r["variant_index"], r["dot"]))
        k = int(r["variant_index"])
        dy = abs(float(g["accuracy_published"]) - float(g["accuracy_generated"])) if g else None
        dx = abs(float(g["x_offset_published"]) - float(g["x_offset_generated"])) if g else None
        rep = g is not None and dy <= TOL and dx <= TOL_X
        d.append({"k": k, "x": float(r["x_pt"]), "y": float(r["y_pt"]),
                  "pos": int(g["normal_draw"]) if g else None,
                  "y_gen": (float(g["accuracy_generated"]) - a) / b if g else None,
                  "x_gen": c + u * (k - 1 + float(g["x_offset_generated"])) if g else None,
                  "diff": dy, "diff_x": dx, "rep": rep})

    page = fitz.open(PDF)[PAGE - 1]
    clip = fitz.Rect(158, 150, 562, 345)        # Figure 6 with its legend, axes and x labels
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip)
    img = np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]
    ext = [clip.x0, clip.x1, clip.y1, clip.y0]

    rep = [r for r in d if r["rep"]]
    other = [r for r in d if not r["rep"]]
    fig, axes = plt.subplots(2, 1, figsize=(10, 10.8), dpi=200)
    for ax in axes:
        ax.imshow(img, extent=ext, interpolation="lanczos")
        ax.set_xlim(clip.x0, clip.x1)
        ax.set_ylim(clip.y1, clip.y0)
        ax.axis("off")
    axes[0].set_title("Figure 6 as published", fontsize=11)
    axes[1].set_title(f"Figure 6: {len(rep)} of {len(d)} dots reproduced by NumPy np.random.seed(101); "
                      f"standard_normal(), uniform()", fontsize=11)
    ax = axes[1]
    ax.scatter([r["x"] for r in other], [r["y"] for r in other], s=22, facecolors="none",
               edgecolors="0.55", linewidths=0.6)
    ax.scatter([r["x"] for r in rep], [r["y"] for r in rep], s=22, facecolors="none",
               edgecolors="#d62728", linewidths=0.7)
    ax.scatter([r["x_gen"] for r in rep], [r["y_gen"] for r in rep], s=9, marker="+", color="black",
               linewidths=0.5)
    for k, (name, mean, ci) in enumerate(TABLE5, 1):
        col = [r for r in rep if r["k"] == k]
        if not col:
            continue
        p = [r["pos"] for r in col]
        ax.annotate(f"normal draws {min(p)}-{max(p)}\n{mean:.2f} + {ci * 5 / 1.96:.3f} z*", (np.mean([r["x"] for r in col]), min(r["y"] for r in col) - 1.8),
                    ha="center", va="bottom", fontsize=4.3, color="#d62728",
                    bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="#d62728", lw=0.3, alpha=0.9))
    handles = [
        Line2D([], [], ls="", marker="o", mfc="none", mec="#d62728", label="published dot, reproduced"),
        Line2D([], [], ls="", marker="+", color="black", label="generated (x offset, accuracy)"),
        Line2D([], [], ls="", marker="o", mfc="none", mec="0.55", label="published dot, not reproduced"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=8, frameon=False, bbox_to_anchor=(0.5, 0.025))
    fig.text(0.5, 0.006, f"z* = the variant's 25 draws standardised to mean 0, SD 1 (population SD).\n"
             f"x offsets: -0.14 + 0.28 u, uniform draws 0-249 after the normals.   max |published - generated|: "
             f"{max(r['diff'] for r in rep):.1e} accuracy points, {max(r['diff_x'] for r in rep):.1e} category units",
             ha="center", fontsize=7.5, color="0.3")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.96, bottom=0.07, hspace=0.08)
    fig.savefig(OUT / "figure_6_overlay.png")
    plt.close(fig)
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
