"""Consistency checks on Figure 6 that need no generator model beyond replay.py's recipe.

Reads the extracted dots (<name>.csv), the drawn box-plot elements (box_elements.csv) and the
Table 5 values typed in replay.py. Prints numbered observations.

Run:  python checks.py
"""

import csv
from pathlib import Path

import numpy as np

from replay import DATA, N, TABLE5, TOL

HERE = Path(__file__).resolve().parent


def main():
    dots = list(csv.DictReader(open(DATA, encoding="utf-8")))
    boxes = list(csv.DictReader(open(HERE / "box_elements.csv", encoding="utf-8")))
    groups = {k: np.array([float(r["accuracy_pct"]) for r in dots if int(r["variant_index"]) == k])
              for k in range(1, len(TABLE5) + 1)}

    print("1. Group means of the plotted dots equal the Table 5 accuracy means")
    worst = 0.0
    for k, (name, mean, ci) in enumerate(TABLE5, 1):
        m = groups[k].mean()
        worst = max(worst, abs(m - mean))
        print(f"   {name:30s} n={len(groups[k])}  dots mean {m:.5f}   Table 5 {mean:.2f}")
    print(f"   largest |dots mean - Table 5 mean| = {worst:.1e} (all {len(TABLE5)} variants)")

    print("2. 1.96 x SD / sqrt(25) of each variant's 25 dots (population SD) equals its Table 5 95% CI")
    worst, ratios = 0.0, []
    for k, (name, mean, ci) in enumerate(TABLE5, 1):
        ratios.append(2.776 * groups[k].std(ddof=1) / np.sqrt(5) / ci)
        v = 1.96 * groups[k].std() / np.sqrt(N)
        worst = max(worst, abs(v - ci))
        print(f"   {name:30s} 1.96*SD/5 = {v:.5f}   Table 5 CI {ci:.2f}   "
              f"(t-interval of the caption with s = SD of dots: {2.776 * groups[k].std(ddof=1) / np.sqrt(5):.3f})")
    print(f"   largest difference {worst:.1e}. Table 5's caption says its CI is t0.975,4*s/sqrt(5) across "
          f"K=5 fold models; with s = SD of the dots that interval is {np.mean(ratios):.2f} times "
          f"the printed CI for every variant (range {min(ratios):.3f}-{max(ratios):.3f}).")

    print("3. The drawn box-plot elements equal statistics of the plotted dots")
    worst = {}
    for k, (name, mean, ci) in enumerate(TABLE5, 1):
        x = groups[k]
        q1, med, q3 = np.percentile(x, [25, 50, 75])
        iqr = q3 - q1
        lo = x[x >= q1 - 1.5 * iqr].min()
        hi = x[x <= q3 + 1.5 * iqr].max()
        want = {"box_top (Q3)": q3, "box_bottom (Q1)": q1, "median": med, "mean": x.mean(),
                "upper_cap": hi, "lower_cap": lo}
        for r in boxes:
            if r["variant"] == name:
                d = abs(float(r["accuracy_pct"]) - want[r["element"]])
                worst[r["element"]] = max(worst.get(r["element"], 0), d)
    for e, d in worst.items():
        print(f"   {e:16s} largest |drawn - computed from dots| over 10 variants = {d:.1e} accuracy points")
    print("   (quartiles: linear interpolation; whiskers: furthest dot within 1.5 IQR, as matplotlib's boxplot)")

    print("4. The paper's text figures for the ablation equal the dot means")
    full = groups[10].mean()
    print(f"   'the full model achieved ... an accuracy of 87.36%' (Section 4.4): Full Model dots mean {full:.4f}")
    print(f"   'Simple concatenation achieved only 80.76% accuracy': dots mean {groups[9].mean():.4f}")
    print(f"   'When semantic context was removed, accuracy decreased to 83.18%': dots mean {groups[1].mean():.4f}")

    print("5. Negative control: the same recipe with other seeds does not reproduce the dots")
    pub = np.concatenate([groups[k] for k in range(1, 11)])
    best = (np.inf, None)
    for seed in range(0, 10001):
        if seed == 101:
            continue
        rs = np.random.RandomState(seed)
        g = []
        for name, mean, ci in TABLE5:
            z = rs.standard_normal(N)
            g.append(mean + ci * np.sqrt(N) / 1.96 * (z - z.mean()) / z.std())
        d = np.abs(pub - np.concatenate(g))
        if d.max() < best[0]:
            best = (d.max(), seed)
    print(f"   seeds 0-10000 except 101 (10,000 seeds): smallest max |published - generated| = {best[0]:.3f} "
          f"accuracy points (seed {best[1]}); with seed 101 it is below {TOL}")

    print("6. Drawing order")
    order = [int(r["draw_order"]) for r in dots]
    vi = [int(r["variant_index"]) for r in dots]
    print(f"   the PDF draws the 250 dots in one run (drawing items {min(order)}-{max(order)}), variant by "
          f"variant from left to right: {vi == sorted(vi) and order == sorted(order)}; "
          f"stream position = drawing position for every dot")

    print("7. Dots outside the plotting frame")
    ya = [r for r in csv.DictReader(open(HERE / "axes.csv")) if r["axis"] == "y"][0]
    bottom = float(ya["calib_a"]) + float(ya["calib_b"]) * FRAME_BOTTOM_PT
    low = [r for r in dots if float(r["accuracy_pct"]) < bottom]
    print(f"   the axis frame ends at {bottom:.2f}% (frame line at y = {FRAME_BOTTOM_PT} pt); "
          f"{len(low)} dot(s) lie below it and are hidden by the frame's clip in the published figure:")
    for r in low:
        v = float(r["accuracy_pct"])
        end = " (the variant's lowest dot: its lower whisker is drawn down to it)" if v == groups[int(r["variant_index"])].min() else ""
        print(f"   {r['variant']}, dot {r['dot']}: {v:.4f}%{end}")
    print("   both are drawn in the PDF; replay.py reproduces them like every other dot")


FRAME_BOTTOM_PT = 305.4555   # the axes' bottom spine (x-axis line) of Figure 6, page 28


if __name__ == "__main__":
    main()
