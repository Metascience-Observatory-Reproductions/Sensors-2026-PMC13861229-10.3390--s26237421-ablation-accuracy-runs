# Reproducing data in "Physical–Semantic Multimodal Sensing with Large Language Models for Cross-Scale State Modeling and Prediction" with a random number generator

**Summary**

- All 250 dots of Figure 6 (PDF page 28; "Accuracy (%)", ten ablation variants, 25 dots each) are reproduced on both axes by NumPy's legacy seeded generator: 250 of 250 heights and 250 of 250 sideways positions, 500 coordinates in all.
- Recipe: `np.random.seed(101)`; for each variant, 25 standard-normal draws, rescaled so that their mean is the variant's accuracy mean in Table 5 and their (population) SD is the Table 5 95% CI × 5 / 1.96. The sideways jitter is the next 250 draws of the same stream, `np.random.uniform(-0.14, 0.14)`. No constant is fitted: the largest difference is 1.04e-05 accuracy points.
- The paper presents the dots as accuracies from "25 repeated Monte Carlo runs" with "independent random seeds and stochastic sensor dropout masks" (Section 4.4). It does not say that the plotted values were generated, and its Methods state that no synthetic data were used.
- Each variant's 25 dots have exactly the Table 5 mean; the boxes, medians, means and whiskers drawn in Figure 6 are the statistics of the same 250 dots (`checks.py`, items 1 and 3).

## Paper

Chenjia Huang, Shangshan Chen, Bocheng Zhou, Yinuo Wang, Surui Hua, Yuanbing Liao, Manzhou Li. "Physical–Semantic Multimodal Sensing with Large Language Models for Cross-Scale State Modeling and Prediction". *Sensors* 26(23), 7421 (2026). DOI: [10.3390/s26237421](https://doi.org/10.3390/s26237421). Europe PMC: [PMC13861229](https://europepmc.org/article/PMC/PMC13861229).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Open the article PDF ([https://doi.org/10.3390/s26237421](https://doi.org/10.3390/s26237421), or the PMC copy at https://pmc-oa-opendata.s3.amazonaws.com/PMC13861229.1/PMC13861229.1.pdf) at page 28, Figure 6: a box-and-dot plot of "Accuracy (%)" for ten "Ablation Variants", 25 dots per variant. The values are the positions of the 250 dots in the figure's vector graphics. `Sensors-2026-PMC13861229-10.3390--s26237421-ablation-accuracy-runs.csv` in this repository holds them, one row per dot in the order the PDF draws them: PDF coordinates (`x_pt`, `y_pt`), the accuracy read off the y axis, and the sideways offset from the variant's x tick. `extract_figure_points.py` rebuilds this file from the PDF (save it as `sources/10.3390--s26237421.pdf` first) and `axes.csv` lists the tick marks used to calibrate both axes. The means and CIs used by the recipe are in Table 5 of the article, column "Accuracy (%)".
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Sensors-2026-PMC13861229-10.3390--s26237421-ablation-accuracy-runs.git
   cd Sensors-2026-PMC13861229-10.3390--s26237421-ablation-accuracy-runs
   ```
3. **Install.** Python 3, then:
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState` (what `np.random.seed` sets), whose stream has not changed between NumPy versions. `pymupdf` and `matplotlib` are needed only for `extract_figure_points.py` and `make_overlays.py`.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Figure 6 (PDF page 28): 250 dots, 10 variants of 25, NumPy np.random.seed(101)
     variant                        normal draws  accuracy                     heights  x offsets
     w/o Semantic Context             0- 24       83.18 + 2.3214 * z_std    25/25    25/25
     w/o Reliability-Aware Fusion    25- 49       82.71 + 2.3980 * z_std    25/25    25/25
     w/o Cross-Modal Attention       50- 74       83.64 + 2.2704 * z_std    25/25    25/25
     w/o Cross-Scale Alignment       75- 99       82.36 + 2.4490 * z_std    25/25    25/25
     w/o Temporal State Modeling    100-124       81.52 + 2.5765 * z_std    25/25    25/25
     w/o Scene-Aware Gating         125-149       84.02 + 2.2194 * z_std    25/25    25/25
     w/o Shared Trans. Decoder      150-174       83.47 + 2.2959 * z_std    25/25    25/25
     w/o Task Routing               175-199       84.38 + 2.1684 * z_std    25/25    25/25
     Simple Concatenation           200-224       80.76 + 2.6531 * z_std    25/25    25/25
     Full Model                     225-249       87.36 + 1.9898 * z_std    25/25    25/25
     x offset = -0.14 + 0.28 * u, uniform draws 0-249 after the 250 normal draws
   largest |published - generated|: accuracy 1.04e-05 points (tolerance 0.0001), x offset 3.11e-06 category units (tolerance 0.0001)
   250 of 250 plotted dots reproduced on both axes (500 of 500 coordinates); wrote compare.csv
   ```
   Success is the last line `250 of 250 plotted dots reproduced on both axes`, with exit status 0. The script writes `compare.csv`: published, generated and diff for both coordinates of every dot.
5. **Check it by hand, without this repository's code.** Paste into a Python session with NumPy:
   ```python
   import numpy as np
   np.random.seed(101)
   z = np.random.standard_normal(250)              # 10 variants x 25 runs
   x = np.random.uniform(-0.14, 0.14, 250)         # sideways offsets, drawn next
   z1 = z[:25]                                     # w/o Semantic Context: 83.18 ± 0.91
   acc = 83.18 + 0.91 * 5 / 1.96 * (z1 - z1.mean()) / z1.std()
   print(np.round(acc[:4], 4), round(acc.mean(), 4))
   print(np.round(x[:4], 4))
   ```
   Output:
   ```
   [87.9574 83.8378 84.3924 83.5914] 83.18
   [ 0.1078  0.1396 -0.0353 -0.1118]
   ```
   These are the first four dots of "w/o Semantic Context" (the leftmost box) in the order the PDF draws them: accuracy 87.9574, 83.8378, 84.3924, 83.5914 and x offset 0.1078, 0.1396, −0.0353, −0.1118 (rows 1–4 of the CSV, columns `accuracy_pct` and `x_offset`). The first is the dot at the top of that box's upper whisker. The mean of the 25 is the Table 5 value 83.18.

## Figure

Figure 6 shows, for each of nine "w/o" ablation variants and the "Full Model", a box plot with 25 dots; the legend reads "Ablation Variants", "Full Model (Ours)", "Median", "Mean" and "Simulated Runs (N = 25)".

- Caption: "Distribution of ablation-study accuracy across 25 repeated Monte Carlo runs" ... "under stochastic sensor dropout and perturbation." (Figure 6)
- Text: "As shown in Figure 6, performance distributions were evaluated over 25 repeated Monte Carlo runs" ... "conducted with independent random seeds and stochastic sensor dropout masks to verify distributional stability across ablation variants" (4.4. Ablation Study of the Major Components)
- Table 5: "Ablation study of the major components in the proposed framework." Its caption says the results are reported as mean ± 95% confidence interval across the K = 5 fold models on the held-out educational test set.
- Methods: "All datasets collected and evaluated in this study represent genuine, empirical observations from deployed physical sensors, municipal IoT platforms, and recruited human participants in Beijing." and "The term “simulated failures” strictly refers to an offline data augmentation and stress-testing strategy (described in Section 3.2) wherein real sensor channels are randomly masked during training" (3.1. Data Collection)
- Data availability: "The data presented in this study are available on request from the corresponding author."

## Finding

```python
import numpy as np

np.random.seed(101)

runs = 25   # dots per variant

# Table 5, Accuracy (%): mean and 95% CI of each variant, left to right in Figure 6
variants = [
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

# heights of the dots: 25 normal draws per variant, set to the table's mean and spread
accuracy = {}
for name, mean, ci in variants:
    z = np.random.standard_normal(runs)
    sd = ci * np.sqrt(runs) / 1.96
    accuracy[name] = mean + sd * (z - z.mean()) / z.std()

# sideways positions of all 250 dots (in units of the gap between boxes), drawn afterwards
offsets = np.random.uniform(-0.14, 0.14, runs * len(variants))
```

- **Heights.** Each variant's 25 accuracies are 25 consecutive standard-normal draws (variant 1: draws 0–24, variant 2: 25–49, through the Full Model: 225–249), shifted and scaled so their mean is exactly the Table 5 mean and their population SD (`std()` with NumPy's default ddof = 0) is CI × 5 / 1.96, which ranges from 1.99 (Full Model) to 2.65 (Simple Concatenation) accuracy points.
- **Sideways positions.** The offset of each dot from its variant's x tick is `-0.14 + 0.28 u`, where `u` are the next 250 uniform draws of the same stream, in the same dot order. One seeded program drew the heights of all ten variants and then the jitter.
- The constants are the printed Table 5 means and CIs, 1.96, 25 and ±0.14; none is fitted.
- The paper does not say that the dots were generated. It describes them as the results of 25 Monte Carlo evaluation runs per variant.
- To run and check it, see "How to reproduce".

## Published vs generated values

First and last dot of each variant (draw = position in the normal stream; the x offset uses the same position in the uniform stream). All 250 rows are in `compare.csv`.

<table>
<tr><th rowspan="2">Variant</th><th rowspan="2">dot</th><th rowspan="2">draw</th><th colspan="2">Accuracy (%)</th><th colspan="2">x offset (category units)</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>w/o Semantic Context</td><td>1</td><td>0</td><td>87.95737</td><td>87.95737</td><td>0.10778</td><td>0.10778</td></tr>
<tr><td>w/o Semantic Context</td><td>25</td><td>24</td><td>82.32576</td><td>82.32575</td><td>-0.01943</td><td>-0.01943</td></tr>
<tr><td>w/o Reliability-Aware Fusion</td><td>1</td><td>25</td><td>83.13074</td><td>83.13074</td><td>0.11543</td><td>0.11544</td></tr>
<tr><td>w/o Reliability-Aware Fusion</td><td>25</td><td>49</td><td>80.33313</td><td>80.33313</td><td>-0.12767</td><td>-0.12767</td></tr>
<tr><td>w/o Cross-Modal Attention</td><td>1</td><td>50</td><td>81.41551</td><td>81.41551</td><td>0.11768</td><td>0.11768</td></tr>
<tr><td>w/o Cross-Modal Attention</td><td>25</td><td>74</td><td>85.36668</td><td>85.36668</td><td>0.01818</td><td>0.01818</td></tr>
<tr><td>w/o Cross-Scale Alignment</td><td>1</td><td>75</td><td>77.56902</td><td>77.56902</td><td>-0.08032</td><td>-0.08032</td></tr>
<tr><td>w/o Cross-Scale Alignment</td><td>25</td><td>99</td><td>79.70511</td><td>79.70511</td><td>0.11100</td><td>0.11100</td></tr>
<tr><td>w/o Temporal State Modeling</td><td>1</td><td>100</td><td>86.49720</td><td>86.49720</td><td>0.12238</td><td>0.12238</td></tr>
<tr><td>w/o Temporal State Modeling</td><td>25</td><td>124</td><td>77.09987</td><td>77.09986</td><td>0.10733</td><td>0.10734</td></tr>
<tr><td>w/o Scene-Aware Gating</td><td>1</td><td>125</td><td>84.21215</td><td>84.21215</td><td>-0.12313</td><td>-0.12314</td></tr>
<tr><td>w/o Scene-Aware Gating</td><td>25</td><td>149</td><td>88.77111</td><td>88.77111</td><td>0.12304</td><td>0.12304</td></tr>
<tr><td>w/o Shared Trans. Decoder</td><td>1</td><td>150</td><td>81.84344</td><td>81.84344</td><td>0.02632</td><td>0.02632</td></tr>
<tr><td>w/o Shared Trans. Decoder</td><td>25</td><td>174</td><td>84.50510</td><td>84.50510</td><td>-0.08377</td><td>-0.08377</td></tr>
<tr><td>w/o Task Routing</td><td>1</td><td>175</td><td>82.70670</td><td>82.70670</td><td>-0.00093</td><td>-0.00093</td></tr>
<tr><td>w/o Task Routing</td><td>25</td><td>199</td><td>80.60702</td><td>80.60702</td><td>-0.13015</td><td>-0.13015</td></tr>
<tr><td>Simple Concatenation</td><td>1</td><td>200</td><td>79.21867</td><td>79.21867</td><td>0.04399</td><td>0.04399</td></tr>
<tr><td>Simple Concatenation</td><td>25</td><td>224</td><td>82.73044</td><td>82.73044</td><td>-0.08029</td><td>-0.08029</td></tr>
<tr><td>Full Model</td><td>1</td><td>225</td><td>85.58764</td><td>85.58764</td><td>-0.05685</td><td>-0.05685</td></tr>
<tr><td>Full Model</td><td>25</td><td>249</td><td>85.24441</td><td>85.24441</td><td>-0.02897</td><td>-0.02897</td></tr>
</table>

## Figure overlays

Red ring: a published dot that `replay.py` reproduces; black `+`: the generated dot (generated x offset and accuracy); grey ring: a dot not reproduced (none in this figure).

![Figure 6: 250 of 250 points reproduced](overlays/figure_6_overlay.png)

Figure 6 of Huang et al. 2026 (CC BY 4.0), with markers added.

## Supporting observations

`python checks.py` prints:

1. **Group means.** The 25 dots of each variant average to the Table 5 accuracy mean (largest difference 4.9e-06), so the text's "accuracy of 87.36%" for the full model, "80.76%" for simple concatenation and "83.18%" without semantic context are the means of the plotted dots (item 4).
2. **Spread.** For every variant, 1.96 × SD / √25 of the dots equals the Table 5 CI (largest difference 1.6e-07). Table 5's caption gives its CI as a t-interval across K = 5 fold models; computed that way from the dots' own SD, the interval would be 3.23 times the printed one for every variant.
3. **Box plots.** The quartiles, medians, dashed means and whisker caps drawn in Figure 6 equal the statistics of the 250 dots (largest difference 9.9e-06 accuracy points), so the boxes were computed from the same values.
4. **Negative control.** The same recipe with each of 10,000 other seeds (0–10000 except 101) misses by at least 7.065 accuracy points.
5. **Drawing order.** The PDF draws the 250 dots in one run, variant by variant from left to right; each dot's stream position equals its drawing position.
6. **Dots outside the frame.** Two "Simple Concatenation" dots (75.3166% and 74.4269%) lie below the axis frame at 75.50% and are hidden by the plot's clip in the published figure; the lower whisker is drawn down to the second. Both are in the PDF and both reproduce.

## Not explained

- Nothing in Figure 6: every dot reproduces on both axes.
- Why the dots' SD equals the Table 5 CI × 5 / 1.96 (the CI read as a normal-approximation interval of 25 runs), while the Table 5 caption describes the CI as a t-interval across five fold models. No other values of the paper were checked against a generator beyond the screen.

## Open checks

- The screen tested 41 table columns from the nine tables of the article XML (no match) and 47 plotted sequences from the PDF's vector figures; only Figure 6 gave a reported finding. The other figures (Figures 4 and 5) and Tables 2–9 were not examined further here.
- No earlier version (preprint or thesis) was found in a Europe PMC search by title and authors.

## Technical notes

- **The kit's counts.** The automatically generated kit in `rngdetect_replay_kit/` (section "Generator details" below) fits each variant separately in raw PDF coordinates and compares with a tolerance of about 2e-08 pt, half a step of the coordinates' printed digits. Coordinates read from a PDF carry float32 precision (about 1.5e-05 pt near y = 200 pt), so it counts only 1 of 238 values as reproduced, although all 250 of its fitted values lie within 4.3e-05 pt of the dots (its `compare.csv`). This repository's `replay.py` uses the axis units and the stated tolerances instead, and needs no fitted constants.
- **Stream bookkeeping.** NumPy's legacy normal generator makes normals in pairs; 25 per call leaves one cached for the next call, so ten calls of 25 give the same 250 values as one call of 250. The uniform draws for the jitter start after the 250th normal.
- **Equivalent calls.** `np.random.normal(mean, sd, 25)` followed by the same rescaling gives the same dots up to floating-point rounding, since the rescaling removes the mean and SD of the draws.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access article-PDF screen, 2026-12-20).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## Related reproductions

The corresponding author, Manzhou Li (China Agricultural University and Peking University, Beijing, in each paper), is the last author of four other papers whose ablation box-and-dot figures are reproduced the same way: means taken from a table of the paper, normal draws from a fixed NumPy seed, and the dots' sideways jitter from the next uniform draws of the same stream.

- [Sensors-2026-PMC13120609-10.3390--s26082418-ablation-accuracy-dots](https://github.com/Metascience-Observatory-Reproductions/Sensors-2026-PMC13120609-10.3390--s26082418-ablation-accuracy-dots): Shi L, et al. "Artificial Intelligence-Driven Multimodal Sensor Fusion for Complex Market Systems via Federated Transformer-Based Learning". *Sensors* 26(8) (2026). Shared author: Manzhou Li. Figure 6: `np.random.seed(42)`, Table 6 means, then uniform jitter.
- [Sensors-2026-PMC13120463-10.3390--s26082319-ablation-f1-boxplot](https://github.com/Metascience-Observatory-Reproductions/Sensors-2026-PMC13120463-10.3390--s26082319-ablation-f1-boxplot): Sun H, et al. "A Cross-Modal Temporal Alignment Framework for Artificial Intelligence-Driven Sensing in Multilingual Risk Monitoring". *Sensors* 26(8) (2026). Shared author: Manzhou Li. Figure 6: `np.random.seed(42)`, Table 4 means, then uniform jitter.
- [Sensors-2026-PMC13568306-10.3390--s26175322-ablation-accuracy-dots](https://github.com/Metascience-Observatory-Reproductions/Sensors-2026-PMC13568306-10.3390--s26175322-ablation-accuracy-dots): Zhou Z, et al. "Reliable Hardware Sensor and Large Language Model Fusion for Intelligent Short-Term Market Risk Sensing and Prediction". *Sensors* 26(17) (2026). Shared authors: Surui Hua, Manzhou Li. Figure 6: `np.random.seed(42)`, Table 7 means with SD / 1.96, then uniform jitter.
- [Sensors-2026-PMC13709099-10.3390--s26206488-ablation-roc-auc-dots](https://github.com/Metascience-Observatory-Reproductions/Sensors-2026-PMC13709099-10.3390--s26206488-ablation-roc-auc-dots): Wu X, et al. "Environmental Sensing and Borrower Feature Interaction for Uncertainty-Aware Loan Risk Prediction Under Extreme Climatic Conditions". *Sensors* 26(20) (2026). Shared author: Manzhou Li. Figure 6: `default_rng` seeds 100–108, standard normals rescaled to the Table 6 mean and CI, as here.
- Related flagged paper (no reproduction repo yet): Chen Y, et al. "Cross-Regional Food Spoilage Monitoring with Weakly Supervised Learning from Images and Environmental Sensors". *Foods* 15(23) (2026), doi:10.3390/foods15234223; shared author Manzhou Li.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13861229.1/PMC13861229.1.pdf [page 28], y 'p28-fam0' | `np.random.seed(101)`, then `244.8958166003167 + -16.920406546619283 * np.random.standard_normal(25)` | — | 0–24 | 0 of 24 |
| F1B2 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13861229.1/PMC13861229.1.pdf [page 28], y 'p28-fam0' | `np.random.seed(101)`, then `249.62525048826052 + -23.86707942823065 * np.random.standard_normal(50)` | — | 25–49 | 0 of 23 |
| F1B3 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13861229.1/PMC13861229.1.pdf [page 28], y 'p28-fam0' | `np.random.seed(101)`, then `240.10682668567478 + -19.65013157092452 * np.random.standard_normal(75)` | — | 50–74 | 0 of 24 |
| F1B4 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13861229.1/PMC13861229.1.pdf [page 28], y 'p28-fam0' | `np.random.seed(101)`, then `245.2568745131206 + -19.86414263477759 * np.random.standard_normal(100)` | — | 75–99 | 0 of 25 |
| F1B5 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13861229.1/PMC13861229.1.pdf [page 28], y 'p28-fam0' | `np.random.seed(101)`, then `250.80558104578958 + -24.423943743863724 * np.random.standard_normal(125)` | — | 100–124 | 0 of 23 |
| F1B6 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13861229.1/PMC13861229.1.pdf [page 28], y 'p28-fam0' | `np.random.seed(101)`, then `237.92211236948106 + -20.512590790269215 * np.random.standard_normal(150)` | — | 125–149 | 0 of 24 |
| F1B7 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13861229.1/PMC13861229.1.pdf [page 28], y 'p28-fam0' | `np.random.seed(101)`, then `234.34401807844844 + -17.450632736323094 * np.random.standard_normal(175)` | — | 150–174 | 0 of 24 |
| F1B8 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13861229.1/PMC13861229.1.pdf [page 28], y 'p28-fam0' | `np.random.seed(101)`, then `225.81063124043962 + -17.039894006502863 * np.random.standard_normal(200)` | — | 175–199 | 0 of 24 |
| F1B9 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13861229.1/PMC13861229.1.pdf [page 28], y 'p28-fam0' | `np.random.seed(101)`, then `266.3741062473056 + -26.229735100328483 * np.random.standard_normal(225)` | — | 200–224 | 0 of 24 |
| F1B10 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13861229.1/PMC13861229.1.pdf [page 28], y 'p28-fam0' | `np.random.seed(101)`, then `202.77917078664868 + -15.371076622110245 * np.random.standard_normal(250)` | — | 225–249 | 1 of 23 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this file |
| `Sensors-2026-PMC13861229-10.3390--s26237421-ablation-accuracy-runs.csv` | the 250 dots of Figure 6: variant, PDF coordinates, accuracy, x offset |
| `axes.csv` | tick marks of both axes and the axis calibrations |
| `box_elements.csv` | drawn box edges, medians, means and whisker caps of Figure 6 |
| `extract_figure_points.py` | reads the three CSV files above from the article PDF (`sources/`) |
| `replay.py` | regenerates every dot with NumPy and writes `compare.csv`; exits non-zero on any mismatch |
| `compare.csv` | published, generated and diff for both coordinates of every dot |
| `checks.py` | means, spreads, box-plot elements, negative control, drawing order |
| `make_overlays.py` | draws `overlays/figure_6_overlay.png` |
| `overlays/figure_6_overlay.png` | Figure 6 as published and with the reproduced dots marked |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py   # needs sources/10.3390--s26237421.pdf
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "This research received no external funding."
