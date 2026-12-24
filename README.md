# Reproducing data in "Analysis of Aroma Components in 30 Varieties of Peony Flowers" with a random number generator

## Summary

- **What is reproduced.** All 10,640 randomly drawn replicate values in Supplementary Tables S4 (7,020 relative contents) and S5 (3,620 ROAV values), "Replicate-level relative contents (n = 5)" for 30 peony cultivars, equal the output of NumPy's legacy generator seeded with 42. The constant and "-" cells of both sheets also follow from the same rules, so every one of the 15,450 cells is accounted for.
- **Recipe.** Each table is made from its summary table (S1 for S4, S2 for S5), printed as "mean±SD" per cultivar. For every cell with a non-zero SD, in sheet order, the program draws five standard normals, rescales them to exactly that mean and SD, and rounds to 6 decimals. Cells printed "<0.100" in S2 get five uniform draws on [0, 0.099) instead.
- **What the paper says they are.** The Methods say "five independent biological replicates were conducted" per cultivar, and the Supplementary Materials list the two tables as "Replicate-level relative contents (n = 5)". We found no statement that any of the values were generated.
- **The screen's lead.** The screen flagged 30 cells of one row (S5, m-Cymene). They are uniform draws 1647–1676 of the same seed-42 stream that produces the rest of S5.
- **Supporting observations.** The paper's one-way ANOVA (Table S6, 61 compounds) is recomputed exactly from S4. The per-replicate ROAVs in S5 do not follow from the per-replicate contents in S4 through the paper's Equation (1): only 8.4% agree within 1%, against 98.9% for the summary tables. Table S4 holds 52 negative relative contents and Table S5 holds 24 negative ROAVs.

## Paper

Fang Xu, Keer Wang, Yi Li, Peng Zhang. "Analysis of Aroma Components in 30 Varieties of Peony Flowers". *Plants* 15(21), 3490 (2026). DOI: [10.3390/plants15213490](https://doi.org/10.3390/plants15213490). Europe PMC: [PMC13765552](https://europepmc.org/article/PMC/PMC13765552).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Download the supplementary zip `plants-15-03490-s001.zip` from the article page, https://www.mdpi.com/article/10.3390/plants15213490/s1 (also in the PMC Open Access copy of the article, PMC13765552). Open:
   - `Supplementary Table S4 .xlsx`, sheet `Sheet1`, cells D4:EW78: 75 rows (compounds, class totals and "Types" counts) by 30 cultivars × replicates N1–N5;
   - `Supplementary Table S5 .xlsx`, sheet `Sheet1`, cells D4:EW31: 28 compounds by 30 cultivars × N1–N5. The screen's 30 cells are row 12 (m-Cymene), DJ12:DS12, DY12:EM12 and ES12:EW12;
   - the inputs: `Supplementary Table S1.xlsx` (cells E4:AH78) and `Supplementary Table S2.xlsx` (cells D4:AG31), printed "mean±SD".

   `table_S4_replicates.csv`, `table_S5_replicates.csv`, `table_S1_summary.csv` and `table_S2_summary.csv` in this repository are cell-for-cell transcriptions of those sheets, so you can check them against the originals.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Plants-2026-PMC13765552-10.3390--plants15213490-peony-aroma-roav.git
   cd Plants-2026-PMC13765552-10.3390--plants15213490-peony-aroma-roav
   ```
3. **Install.** Python 3, then:
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState` (the generator behind `np.random.seed`), whose stream has not changed between NumPy versions.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Table S4 (from Table S1): 11250 cells
      7020 of  7020 normal draws, scaled to the printed mean and SD
      1055 of  1055 constants: ROAV 100, SD 0.000, compound counts
      3175 of  3175 '-' cells
   Table S5 (from Table S2): 4200 cells
      3220 of  3220 normal draws, scaled to the printed mean and SD
       400 of   400 uniform draws on [0, 0.099) for '<0.100'
        30 of    30 constants: ROAV 100, SD 0.000, compound counts
       550 of   550 '-' cells

   S5 m-Cymene, THFX-ZSF (the screen's block): uniform draws 1647-1676, 30 of 30 reproduced

   10640 of 10640 generated cells reproduced (NumPy RandomState(42), Tables S4 and S5).
   ```
   Success is the last line `10640 of 10640 generated cells reproduced ...` and exit status 0. It writes `compare.csv` with the published value, the generated value and their difference for all 15,450 cells.
5. **Check it by hand, without this repository's code.** Paste into a plain Python session:
   ```python
   import numpy as np
   np.random.seed(42)                       # Table S2, first cell: Myrcene, CF, "1.351±0.029"
   z = np.random.normal(0, 1, 5)
   z = (z - z.mean()) / z.std(ddof=1)
   print([round(float(1.351 + 0.029 * x), 6) for x in z])
   u = np.random.RandomState(42).random_sample(1677)   # m-Cymene, THFX: "<0.100"
   print([round(float(0.099 * x), 6) for x in u[1647:1652]])
   ```
   It prints:
   ```
   [1.352544, 1.326544, 1.358726, 1.394569, 1.322617]
   [0.081781, 0.077421, 0.070166, 0.00358, 0.03001]
   ```
   The first line equals Table S5 cells D4:H4 (Myrcene, cultivar CF, N1–N5: 1.352544, 1.326544, 1.358726, 1.394569, 1.322617). The second line equals cells DJ12:DN12 (m-Cymene, cultivar THFX, N1–N5: 0.081781, 0.077421, 0.070166, 0.00358, 0.03001).

## Dataset

Supplementary Tables S4 and S5 hold one value per compound, cultivar and replicate (N1–N5). The paper describes them as:

- Supplementary Materials: "Supplementary Table S4. Aroma components and relative contents from fresh flowers of 30 peony varieties-Replicate-level relative contents (n = 5)." and "Supplementary Table S5. Characteristic aroma components and corresponding ROAV values of fresh flowers of 30 peony varieties-Replicate-level relative contents (n = 5)."
- Methods, 2.3: "For each cultivar, five independent biological replicates were conducted. Each replicate consisted of five flowers sampled from different individual plants of the same cultivar. This experimental design was intended to capture biological variation."
- Methods, 2.6: "Relative quantification of each volatile was accomplished via the peak-area normalization method."
- Results, 3.2: "In this study, based on Supplementary Table S4 , one-way ANOVA was performed to assess differences in compound contents among the 30 peony cultivars". The results are Table S6.
- Data Availability Statement: "Data will be made available on request."

Tables S1 and S2 give the same compounds as "mean±SD" per cultivar. We searched the article for "simulat", "random", "synthetic", "seed", "hypothetical", "illustrat" and "example". The only hit is "providing strong evidence that cultivar effects were substantially greater than random variation" (3.2), which is about the ANOVA, not about generated values.

## Finding

The complete program is `generate.py` (162 lines, most of them the two summary tables as text). Its first part:

```python
"""Generate Supplementary Tables S4 and S5 of Xu et al. 2026 (Plants 15, 3490) from
Supplementary Tables S1 and S2 with NumPy, seed 42.

Every cell of S1 (relative content, %) and S2 (ROAV) is printed as "mean±SD" for one
cultivar. The program walks each summary table row by row, cultivar by cultivar, and writes
five "replicates" N1-N5 for every cell. Writes generated_table_S4.csv and generated_table_S5.csv.
"""
import csv

import numpy as np

CULTIVARS = "CF CX DFG DFH DYZ FS GFCC GGH HFS HGSS HLL HS HYZH HZYY JDHJ JZCY LJ LT LTPX QHLS QL QW THFX TSHX XLDC XTG YFCY YZXY ZFY ZSF".split()


def replicates_from_summary(summary_text, out_file):
    np.random.seed(42)                       # each table starts again from seed 42
    rows = []
    for line in summary_text.strip().splitlines():
        cells = line.split("|")
        name = cells[0]                      # compound, class total or "Types" row
        values = []
        for text in cells[1:]:               # one cell per cultivar, in sheet order
            if text.startswith("<") and "±" not in text:
                # "<0.100": five uniform draws on [0, 0.099)
                five = np.random.uniform(0, 0.099, 5)
                values += [round(float(x), 6) for x in five]
            elif "±" in text and not text.startswith("<"):
                mean, sd = (float(t) for t in text.split("±"))
                if sd == 0:
                    # "0.148±0.000": the mean five times, no draws
                    values += [mean] * 5
                else:
                    # five normal draws, shifted and scaled to the exact mean and SD
                    z = np.random.normal(0, 1, 5)
                    z = (z - z.mean()) / z.std(ddof=1)
                    values += [round(float(mean + sd * x), 6) for x in z]
            elif text.replace(".", "", 1).isdigit():
                # a plain number (ROAV 100, compound counts): repeated, no draws
                values += [float(text)] * 5
            else:
                # "-", "--" and "<0.100±0.027": not detected, no draws
                values += ["-"] * 5
        rows.append([name] + values)
    with open(out_file, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["row"] + [c + " N" + str(k) for c in CULTIVARS for k in range(1, 6)])
        w.writerows(rows)


# Supplementary Table S1: relative contents (%), "mean±SD" per cultivar (columns as CULTIVARS)
S1_RELATIVE_CONTENTS = """
α-Thujene|-|-|0.202±0.021|-|-|0.197±0.020|0.376±0.062|-|0.284±0.022|0.591±0.037|0.188±0.015|0.018±0.001|-|0.125±0.010|0.221±0.221|0.317±0.028|0.014±0.009|-|0.083±0.009|-|0.526±0.042|-|-|0.041±0.011|0.606±0.048|0.068±0.005|0.121±0.011|0.017±0.008|0.186±0.015|0.031±0.002
α-Pinene|0.339±0.035|0.116±0.008|2.194±0.224|0.225±0.031|1.008±0.091|0.122±0.012|0.176±0.009|2.253±0.219|0.459±0.035|0.936±0.074|0.968±0.076|0.021±0.002|0.168±0.021|0.058±0.004|0.216±0.216|0.077±0.221|0.091±0.021|4.806±0.411|0.088±0.021|0.206±0.016|0.298±0.024|1.254±0.099|0.176±0.014|0.058±0.019|0.266±0.021|0.122±0.010|0.385±0.031|0.489±0.051|0.068±0.005|0.111±0.009
# first 53 of 162 lines; the full program is generate.py
```

- **Normal cells.** Every "mean±SD" cell with SD > 0 (1,404 in S1, 644 in S2) gives five `np.random.normal(0, 1, 5)` draws, standardised to mean 0 and SD 1 (n − 1). The five replicates are mean + SD × z, rounded to 6 decimals, so each cultivar's replicates have exactly the printed mean and SD. Wide SDs give negative values: for example S5 β-Caryophyllene, HFS ("0.744±3.722") includes -1.23997, -1.356082 and -2.459785.
- **"<0.100" cells.** The 80 cells of S2 printed "<0.100" give five `np.random.uniform(0, 0.099, 5)` draws each (400 values in S5). S1 has no such cells.
- **No draws.** "-" and "--" cells give "-". Plain numbers are repeated five times: the ROAV of 100 (five cells of S2) and the "Types" count rows of S1. The two "mean±0.000" cells, S1 α-Phellandrene HGSS ("0.001±0.000") and S2 Hexyl acetate XTG ("0.148±0.000"), give the mean five times. The one cell "<0.100±0.027" (S2 Nerol, DYZ) gives "-" in S5.
- **Order.** Each table seeds once with 42 and walks its summary table row by row, cultivar by cultivar, in sheet order, including the class-total rows of S1 (for example "Alcohols"). The two tables therefore share their first draws (observation 7).
- **Derived values.** The class-total rows of S4 are drawn from their own "mean±SD" cells. They are not sums of the compound rows (observation 5). Table S6 is computed from S4 (observation 6).
- The paper does not say that any values were simulated or generated.

To run and check the program, see "How to reproduce".

## Published vs generated values

The first and last generated cells of each table, the screen's block and two other examples, taken from `compare.csv`. Generated values are rounded to 6 decimals, as stored in the cells.

<table>
<tr><th rowspan="2">Table</th><th rowspan="2">Row</th><th rowspan="2">Cultivar</th><th rowspan="2">S1/S2 cell</th><th rowspan="2">Cells</th><th colspan="2">N1</th><th colspan="2">N2</th><th colspan="2">N3</th><th colspan="2">N4</th><th colspan="2">N5</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>S4</td><td>α-Thujene</td><td>DFG</td><td>0.202±0.021</td><td>N4:R4</td><td>0.203118</td><td>0.203118</td><td>0.18429</td><td>0.18429</td><td>0.207595</td><td>0.207595</td><td>0.23355</td><td>0.23355</td><td>0.181447</td><td>0.181447</td></tr>
<tr><td>S4</td><td>m-Cymene</td><td>CF</td><td>0.034±0.003</td><td>D31:H31</td><td>0.030826</td><td>0.030826</td><td>0.031511</td><td>0.031511</td><td>0.033879</td><td>0.033879</td><td>0.038115</td><td>0.038115</td><td>0.035668</td><td>0.035668</td></tr>
<tr><td>S4</td><td>Esters</td><td>ZSF</td><td>12.430±0.982</td><td>ES77:EW77</td><td>12.723925</td><td>12.723925</td><td>12.167859</td><td>12.167859</td><td>11.132838</td><td>11.132838</td><td>13.843383</td><td>13.843383</td><td>12.281995</td><td>12.281995</td></tr>
<tr><td>S5</td><td>Myrcene</td><td>CF</td><td>1.351±0.029</td><td>D4:H4</td><td>1.352544</td><td>1.352544</td><td>1.326544</td><td>1.326544</td><td>1.358726</td><td>1.358726</td><td>1.394569</td><td>1.394569</td><td>1.322617</td><td>1.322617</td></tr>
<tr><td>S5</td><td>β-Caryophyllene</td><td>HFS</td><td>0.744±3.722</td><td>AR11:AV11</td><td>6.651338</td><td>6.651338</td><td>-1.23997</td><td>-1.23997</td><td>2.124499</td><td>2.124499</td><td>-1.356082</td><td>-1.356082</td><td>-2.459785</td><td>-2.459785</td></tr>
<tr><td>S5</td><td>m-Cymene</td><td>THFX</td><td>&lt;0.100</td><td>DJ12:DN12</td><td>0.081781</td><td>0.081781</td><td>0.077421</td><td>0.077421</td><td>0.070166</td><td>0.070166</td><td>0.00358</td><td>0.00358</td><td>0.03001</td><td>0.03001</td></tr>
<tr><td>S5</td><td>m-Cymene</td><td>ZSF</td><td>&lt;0.100</td><td>ES12:EW12</td><td>0.085938</td><td>0.085938</td><td>0.079787</td><td>0.079787</td><td>0.078213</td><td>0.078213</td><td>0.030163</td><td>0.030163</td><td>0.008011</td><td>0.008011</td></tr>
<tr><td>S5</td><td>Geranyl acetate</td><td>ZFY</td><td>0.307±0.153</td><td>EN31:ER31</td><td>0.179869</td><td>0.179869</td><td>0.347562</td><td>0.347562</td><td>0.537176</td><td>0.537176</td><td>0.156026</td><td>0.156026</td><td>0.314367</td><td>0.314367</td></tr>
</table>

All 15,450 cells are in `compare.csv`.

## Supporting observations

`python checks.py` prints these. None of them uses a generator.

1. **Exact means and SDs.** In all 1,404 normal cells of S4 and all 644 of S5, the five replicates have the printed Table S1/S2 mean and SD (n − 1) exactly, to the printed decimals. The largest difference is 4.0e-07.
2. **"<0.100" cells.** The 400 values in S5 run from 0.000632 to 0.098836, with mean 0.0508. A uniform distribution on [0, 0.099) has mean 0.0495. Forty values are below 0.0099.
3. **Negative values.** Table S4 has 52 negative relative contents in 49 cultivar cells (lowest: Citronellol, GGH, -10.987184). Table S5 has 24 negative ROAVs in 17 cultivar cells (lowest: Nerol, QW, -12.718325). Methods 2.6 says the contents come from "peak-area normalization".
4. **Equation (1) only holds for the summary tables.** Applied to the S1 means with the odour thresholds of S2, Equation (1) gives the S2 means: 98.9% of 650 values agree within 1%. Applied replicate by replicate to S4, it gives the S5 replicates in only 8.4% of 3,602 values.
5. **Class totals.** In S1, the class-total rows are the sum of their compounds' means in 188 of 192 cultivar cells (within 1%). In S4 replicate by replicate, they agree in 82 of 960.
6. **Table S6 and the text.** All six statistics of Table S6 (F-value, N varieties, Mean, SD, CV%, B/W CV ratio) are recomputed exactly from S4, for all 61 compounds. Recomputed p-values give 61 of 61 below 0.05 and 60 (98.4%) below 0.001. The mean of the CV% column is 119.74 and the mean B/W ratio is 9.23. Section 3.2 gives "98.4%", "119.74%" and "9.23 times". Because each cultivar's replicates have exactly the S1 mean and SD, these statistics follow from Table S1 alone.
7. **S4 and S5 share draws.** Standardised, the five values of S4 α-Thujene DFG and of S5 Myrcene CF are the same: [0.053, -0.843, 0.266, 1.502, -0.979]. This holds for the first 41 normal cells of the two tables, up to the first "<0.100" cell of S2 (α-Terpinene, HS).

## Figures

Figures 2–4 plot per-cultivar class proportions and PCA results, not replicate values, so there is no figure comparison.

## Not explained

- Every cell of Tables S4 and S5 is reproduced. We did not reconstruct how the "mean±SD" values of Tables S1 and S2 were obtained. S2 follows from S1 through Equation (1) for 98.9% of values (observation 4). Where the other 1.1% differ is not explained.
- Why "<0.100" cells were drawn on [0, 0.099) and not on [0, 0.1) is not explained.

## Open checks

- Whether an earlier version of the article, its review reports or the original GC–MS files hold per-replicate values. The Data Availability Statement says "Data will be made available on request." We did not request them.
- We found no thesis or preprint by the same authors with these tables.

## Technical notes

- Stream: NumPy legacy `RandomState(42)` (Mersenne Twister). `np.random.uniform(0, 0.099, 5)` is 0.099 × `random_sample()`. `np.random.normal` uses the legacy polar method, which uses two uniforms per pair of normals, rejects some pairs, and keeps the second normal of a pair for the next call. So the number of uniforms used per "mean±SD" cell varies, but the order of calls fixes it.
- The screen's block, S5 m-Cymene for cultivars THFX, TSHX, XTG, YFCY, YZXY and ZSF, is uniform draws 1647–1676 (0-based). The only cells between those cultivars are "-" cells (XLDC, ZFY), which use no draws, so the 30 values are consecutive. Draws 0–1646 go to the earlier cells of S5, in sheet order.
- `replay.py` counts a value as reproduced when the generated value rounded to 6 decimals equals the published value rounded to 6 decimals. Three cells (S4 EO18 and E76, S5 AE6) are stored in the .xlsx with 17 significant digits, one unit in the last place away from the 6-decimal number. For example, EO18 is stored as 0.19975300000000001.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-21).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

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
| F1B1 | Supplementary Table S5 .xlsx, Sheet1, m-Cymene (row 12) | `np.random.seed(42)`, then `0 + 0.099 * np.random.random_sample(1677)` | `rng(42)`, then `0 + 0.099 * rand(1677, 1)` | 1647–1676 | 30 of 30 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `table_S4_replicates.csv`, `table_S5_replicates.csv` | Supplementary Tables S4 and S5, transcribed cell for cell |
| `table_S1_summary.csv`, `table_S2_summary.csv` | Supplementary Tables S1 and S2 ("mean±SD"), the inputs |
| `table_S6_anova.csv` | Supplementary Table S6 (one-way ANOVA), for `checks.py` |
| `generate.py` | the generating program: writes `generated_table_S4.csv` and `generated_table_S5.csv` |
| `replay.py` | regenerates S4 and S5 and compares every cell; writes `compare.csv` |
| `compare.csv` | table, cell, row, cultivar, replicate, summary cell, kind, uniform draw position, published, generated, diff |
| `checks.py` | the supporting observations (NumPy, SciPy) |
| `transcribe.py` | how the CSVs were made from the authors' .xlsx files (needs openpyxl and the files in `sources/`) |
| `requirements.txt` | numpy, scipy |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding). "This research was funded by the Special Fund for Laboratory Construction and Safety Operation of Beijing Forestry University grant number [BJFUSY20230009]."
