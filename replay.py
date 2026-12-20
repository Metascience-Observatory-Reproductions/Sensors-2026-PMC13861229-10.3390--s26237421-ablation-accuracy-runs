"""Regenerate the 250 dots of Figure 6 (both coordinates) from NumPy's np.random.seed(101).

Paper: Huang et al., "Physical-Semantic Multimodal Sensing with Large Language Models for
Cross-Scale State Modeling and Prediction", Sensors 26(23), 7421 (2026).
https://doi.org/10.3390/s26237421

The values are the 250 dots of Figure 6 (25 per ablation variant), read from the vector graphics
of the article PDF by extract_figure_points.py and written to the CSV next to this script: the
height of each dot (accuracy, %) and its sideways offset from its variant's x tick (in category
units, 1 = the distance between neighbouring ticks). This script regenerates both with NumPy only:

    np.random.seed(101)
    for each variant, left to right in Figure 6:
        z  = np.random.standard_normal(25)                 # the next 25 normal draws
        sd = CI * sqrt(25) / 1.96                          # CI = the variant's 95% CI in Table 5
        accuracy = MEAN + sd * (z - z.mean()) / z.std()    # MEAN = the variant's mean in Table 5
    offset = np.random.uniform(-0.14, 0.14, 250)           # then 250 uniforms, all dots in order

so each variant's 25 dots have exactly the Table 5 mean, and a (population) SD of CI * 5 / 1.96.
MEAN and CI are the printed Table 5 values; nothing is fitted.

A dot position in a PDF has no printed digits. The comparison uses tolerances of
TOL = 0.0001 accuracy points (0.00085 pt on the page) and TOL_X = 0.0001 category units
(0.0037 pt), both well under 1% of the 2.6 pt dot diameter.

Run:  python replay.py      (needs only numpy; writes compare.csv; exits non-zero on any mismatch)
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "Sensors-2026-PMC13861229-10.3390--s26237421-ablation-accuracy-runs.csv"
TOL = 0.0001          # accuracy percentage points; see the docstring
TOL_X = 0.0001        # category units
N = 25

# Table 5, "Accuracy (%)": mean and 95% confidence interval, in the order of Figure 6
TABLE5 = [
    ("w/o Semantic Context", 83.18, 0.91),
    ("w/o Reliability-Aware Fusion", 82.71, 0.94),
    ("w/o Cross-Modal Attention", 83.64, 0.89),
    ("w/o Cross-Scale Alignment", 82.36, 0.96),
    ("w/o Temporal State Modeling", 81.52, 1.01),
    ("w/o Scene-Aware Gating", 84.02, 0.87),
    ("w/o Shared Trans. Decoder", 83.47, 0.90),
    ("w/o Task Routing", 84.38, 0.85),
    ("Simple Concatenation", 80.76, 1.04),
    ("Full Model", 87.36, 0.78),
]


def generate():
    """(variant, variant index, dot, normal draw, uniform draw, accuracy, offset), in drawing order."""
    rs = np.random.RandomState(101)          # = np.random.seed(101)
    acc = []
    for k, (name, mean, ci) in enumerate(TABLE5):
        z = rs.standard_normal(N)            # normal draws 25k .. 25k+24
        sd = ci * np.sqrt(N) / 1.96
        acc.extend(mean + sd * (z - z.mean()) / z.std())
    off = rs.uniform(-0.14, 0.14, N * len(TABLE5))   # uniform draws 0-249, after the normals
    out = []
    for j in range(N * len(TABLE5)):
        k = j // N
        out.append((TABLE5[k][0], k + 1, j % N + 1, j, j, acc[j], off[j]))
    return out


def fmt(d):
    return "0" if d == 0 else f"{d:.2e}"


def main():
    pub = {(int(r["variant_index"]), int(r["dot"])): r for r in csv.DictReader(open(DATA, encoding="utf-8"))}
    rows, bad, worst, worst_x = [], 0, 0.0, 0.0
    ok = {}
    for name, k, i, pz, pu, g, gx in generate():
        p = pub[(k, i)]
        assert p["variant"] == name
        d = float(p["accuracy_pct"]) - g
        dx = float(p["x_offset"]) - gx
        worst, worst_x = max(worst, abs(d)), max(worst_x, abs(dx))
        good = (abs(d) <= TOL, abs(dx) <= TOL_X)
        bad += not all(good)
        ok.setdefault(k, [0, 0])
        ok[k][0] += good[0]
        ok[k][1] += good[1]
        rows.append({"variant": name, "variant_index": k, "dot": i, "draw_order": p["draw_order"],
                     "normal_draw": pz, "uniform_draw": pu,
                     "accuracy_published": p["accuracy_pct"], "accuracy_generated": repr(float(g)),
                     "accuracy_diff": fmt(d),
                     "x_offset_published": p["x_offset"], "x_offset_generated": repr(float(gx)),
                     "x_offset_diff": fmt(dx)})
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    n = len(rows)
    print(f"Figure 6 (PDF page 28): {n} dots, 10 variants of {N}, NumPy np.random.seed(101)")
    print(f"  {'variant':30s} {'normal draws':13s} {'accuracy':28s} heights  x offsets")
    for k, (name, mean, ci) in enumerate(TABLE5, 1):
        print(f"  {name:30s} {N * (k - 1):3d}-{N * k - 1:3d}       {mean:.2f} + {ci * 5 / 1.96:.4f} * z_std"
              f"    {ok[k][0]:2d}/{N}    {ok[k][1]:2d}/{N}")
    print(f"  x offset = -0.14 + 0.28 * u, uniform draws 0-{n - 1} after the {n} normal draws")
    print(f"largest |published - generated|: accuracy {worst:.2e} points (tolerance {TOL}), "
          f"x offset {worst_x:.2e} category units (tolerance {TOL_X})")
    print(f"{n - bad} of {n} plotted dots reproduced on both axes ({2 * (n - bad)} of {2 * n} coordinates); "
          f"wrote compare.csv")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
