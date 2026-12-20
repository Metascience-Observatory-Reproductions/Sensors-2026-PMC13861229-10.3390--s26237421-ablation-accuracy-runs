"""Read the plotted dots and box-plot elements of Figure 6 out of the article PDF.

Needs PyMuPDF (`pip install pymupdf`) and the article PDF saved as
sources/10.3390--s26237421.pdf (open access, CC BY 4.0; download it from
https://pmc-oa-opendata.s3.amazonaws.com/PMC13861229.1/PMC13861229.1.pdf).
Figure 6 is on PDF page 28. Writes:

  axes.csv              the tick marks of both axes (PDF coordinate, label) and the fitted calibrations
  <name>.csv            one row per plotted dot: variant, dot number, PDF drawing order, x and y
                        coordinates (pt), the accuracy (%) read off the y axis, and the
                        horizontal offset from the variant's x tick in category units (1 = the
                        distance between neighbouring x ticks)
  box_elements.csv      for each variant, the y position (pt) and accuracy of the drawn box edges,
                        median line, mean line (dashed) and whisker caps

How it works: every dot is a filled circle (eight Bezier curves, 2.6 pt wide); its centre is the
centre of its bounding box. The y axis is calibrated from the nine tick marks (a 1.3 pt horizontal
line next to the labels 76, 78, ..., 92): accuracy = a + b * y_pt by least squares (the largest tick
residual is printed). The variant of each dot is the x tick (one per variant, labelled left to right)
nearest to it; the x axis is calibrated from the ten x ticks (x_pt = c + u * category position,
category 0 to 9). Dots are kept in the order in which the PDF draws them.

Run:  python extract_figure_points.py
"""

import csv
import re
import sys
from pathlib import Path

import fitz  # PyMuPDF
import numpy as np

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3390--s26237421.pdf"
NAME = "Sensors-2026-PMC13861229-10.3390--s26237421-ablation-accuracy-runs"
OUT = HERE / f"{NAME}.csv"
AXES = HERE / "axes.csv"
BOXES = HERE / "box_elements.csv"
PAGE = 28

# x tick labels of Figure 6, left to right (the labels are set on two lines in the PDF)
VARIANTS = [
    "w/o Semantic Context", "w/o Reliability-Aware Fusion", "w/o Cross-Modal Attention",
    "w/o Cross-Scale Alignment", "w/o Temporal State Modeling", "w/o Scene-Aware Gating",
    "w/o Shared Trans. Decoder", "w/o Task Routing", "Simple Concatenation", "Full Model",
]


def main():
    if not PDF.exists():
        sys.exit(f"missing {PDF}: save the open-access article PDF there first")
    page = fitz.open(str(PDF))[PAGE - 1]
    words = page.get_text("words")
    dots, yticks, xticks, boxes, lines = [], [], [], [], []
    order = 0
    for d in page.get_drawings(extended=True):
        if d.get("type") in ("clip", "group"):
            continue
        order += 1
        r, ops = d["rect"], "".join(it[0] for it in d["items"])
        if d["type"] == "fs" and ops == "c" * 8 and abs(r.width - 2.6) < 0.2:
            dots.append({"order": order, "x": (r.x0 + r.x1) / 2, "y": (r.y0 + r.y1) / 2})
        elif d["type"] == "fs" and ops == "l" and r.height == 0 and abs(r.width - 1.3) < 0.1:
            yticks.append(r.y0)
        elif d["type"] == "fs" and ops == "l" and r.width == 0 and abs(r.height - 1.9) < 0.1:
            xticks.append(r.x0)
        elif d["type"] == "f" and ops == "llll" and 150 < r.y0 < 320:
            boxes.append(r)
        elif d["type"] == "s" and ops == "l" and r.height == 0 and 150 < r.y0 < 320 and r.width < 25:
            lines.append((r, bool(d.get("dashes") and str(d["dashes"]).strip("[] 0"))))

    # y calibration from the labelled ticks
    tick_rows = []
    for y in sorted(yticks):
        lab = [w[4] for w in words if abs((w[1] + w[3]) / 2 - y) < 4 and w[2] < 187 and w[0] > 160
               and re.fullmatch(r"\d+", w[4])]
        tick_rows.append((y, float(lab[0])))
    ty = np.array([t[0] for t in tick_rows])
    tv = np.array([t[1] for t in tick_rows])
    b, a = np.polyfit(ty, tv, 1)
    print(f"Figure 6: {len(ty)} y ticks, accuracy = {a:.6f} + {b:.8f} * y_pt, "
          f"largest tick residual {np.abs(a + b * ty - tv).max():.2e} %")
    acc = lambda y: a + b * y

    xticks = sorted(xticks)
    assert len(xticks) == len(VARIANTS)
    # x calibration: category k (0-9) sits at its x tick; category position = (x_pt - c) / u
    u, c = np.polyfit(np.arange(len(xticks)), xticks, 1)
    print(f"Figure 6: {len(xticks)} x ticks, one category = {u:.6f} pt, largest tick residual "
          f"{np.abs(c + u * np.arange(len(xticks)) - xticks).max():.2e} pt")
    counter = {}
    rows = []
    for d in dots:  # drawing order
        k = int(np.argmin([abs(d["x"] - x) for x in xticks]))
        counter[k] = counter.get(k, 0) + 1
        rows.append({"variant": VARIANTS[k], "variant_index": k + 1, "dot": counter[k],
                     "draw_order": d["order"], "x_pt": f"{d['x']:.5f}", "y_pt": f"{d['y']:.5f}",
                     "accuracy_pct": f"{acc(d['y']):.7f}",
                     "x_offset": f"{(d['x'] - c) / u - k:.7f}"})
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    with open(AXES, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["figure", "page", "axis", "tick_pt", "tick_label", "calib_a", "calib_b"])
        for y, v in tick_rows:   # y axis: accuracy = calib_a + calib_b * y_pt
            w.writerow(["Figure 6", PAGE, "y", f"{y:.5f}", f"{v:g}", repr(float(a)), repr(float(b))])
        for k, x in enumerate(xticks):   # x axis: x_pt = calib_a + calib_b * category position
            w.writerow(["Figure 6", PAGE, "x", f"{x:.5f}", VARIANTS[k], repr(float(c)), repr(float(u))])

    brow = []
    for k, x in enumerate(xticks):
        box = [r for r in boxes if r.x0 < x < r.x1][0]
        hl = [(r, dashed) for r, dashed in lines if r.x0 - 0.5 <= x <= r.x1 + 0.5]
        med = [r.y0 for r, dashed in hl if not dashed and r.width > 15]
        mean = [r.y0 for r, dashed in hl if dashed]
        caps = sorted(r.y0 for r, dashed in hl if not dashed and r.width < 12)
        el = {"box_top (Q3)": box.y0, "box_bottom (Q1)": box.y1, "median": med[0], "mean": mean[0],
              "upper_cap": caps[0], "lower_cap": caps[-1]}
        for name, y in el.items():
            brow.append({"variant": VARIANTS[k], "element": name, "y_pt": f"{y:.4f}",
                         "accuracy_pct": f"{acc(y):.5f}"})
    with open(BOXES, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(brow[0]))
        w.writeheader()
        w.writerows(brow)
    print(f"wrote {OUT.name}: {len(rows)} dots, per variant {sorted(set(counter.values()))}; "
          f"wrote {AXES.name}, {BOXES.name}")


if __name__ == "__main__":
    main()
