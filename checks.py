"""Consistency checks on Supplementary Tables S1, S2, S4, S5 and S6 that need no generator.

Reads the transcribed CSVs (table_S*.csv) and prints numbered observations. NumPy and SciPy.
"""

import csv
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent


def read(name):
    rows = list(csv.reader(open(HERE / name, encoding="utf-8")))
    return rows[0], rows[1:]


def num(x):
    try:
        return float(x)
    except ValueError:
        return None


def ms(text):
    """'1.351±0.029' -> (1.351, 0.029, decimals of mean, decimals of SD); else None."""
    if "±" not in text or text.startswith("<"):
        return None
    m, s = text.split("±")
    dec = lambda t: len(t.split(".")[1]) if "." in t else 0
    return float(m), float(s), dec(m), dec(s)


h1, S1 = read("table_S1_summary.csv")
h2, S2 = read("table_S2_summary.csv")
h4, S4 = read("table_S4_replicates.csv")
h5, S5 = read("table_S5_replicates.csv")
h6, S6 = read("table_S6_anova.csv")
CULT = h1[4:]
assert CULT == h2[3:]
SUMMARY = {"S4": (S1, 4, S4), "S5": (S2, 3, S5)}


def reps(row, c):
    """The five replicate cells N1-N5 of cultivar index c in an S4/S5 row (label columns 3)."""
    return row[3 + 5 * c: 8 + 5 * c]


n_obs = 0


def obs(text):
    global n_obs
    n_obs += 1
    print(f"\n{n_obs}. {text}")


# 1. replicate means and SDs equal the printed mean±SD exactly
obs("Each cultivar's five replicates have exactly the printed mean and SD (n-1) of Table S1/S2")
for t, (summ, nlab, rep) in SUMMARY.items():
    n = same = 0
    worst = 0.0
    for srow, rrow in zip(summ, rep):
        for c in range(len(CULT)):
            p = ms(srow[nlab + c])
            v = [num(x) for x in reps(rrow, c)]
            if p is None or p[1] == 0 or None in v:
                continue
            n += 1
            m, s = np.mean(v), np.std(v, ddof=1)
            same += round(m, p[2]) == p[0] and round(s, p[3]) == p[1]
            worst = max(worst, abs(m - p[0]), abs(s - p[1]))
    print(f"   Table {t}: {same} of {n} cultivar cells; largest |difference| {worst:.1e} "
          f"(the replicates are printed to 6 decimals)")

# 2. "<0.100" cells
obs("Table S2 cells printed '<0.100' hold five values spread over 0-0.099 in Table S5")
v5 = []
cells = 0
for srow, rrow in zip(S2, S5):
    for c in range(len(CULT)):
        if srow[3 + c] == "<0.100":
            cells += 1
            v5 += [num(x) for x in reps(rrow, c)]
v5 = np.array(v5)
print(f"   {cells} cells, {len(v5)} values: min {v5.min():.6f}, max {v5.max():.6f}, "
      f"mean {v5.mean():.4f} (uniform on [0, 0.099): 0.0495); "
      f"{np.sum(v5 < 0.0099)} values below 0.0099, {np.sum(v5 >= 0.0891)} at 0.0891 or above")
print("   Table S1 has no '<0.100' cells:", sum(x.startswith("<") for r in S1 for x in r[4:]))

# 3. negative values
obs("Negative relative contents (Table S4) and negative ROAVs (Table S5)")
for t, rows in (("S4", S4), ("S5", S5)):
    neg = [(r[0], CULT[(j - 3) // 5], float(x)) for r in rows for j, x in enumerate(r) if j >= 3
           and num(x) is not None and num(x) < 0]
    cells = sorted({(a, b) for a, b, _ in neg})
    print(f"   Table {t}: {len(neg)} negative values in {len(cells)} cultivar cells; most negative "
          f"{min(neg, key=lambda z: z[2])}")

# 4. Equation (1): ROAV from relative contents
obs("ROAV, Equation (1), recomputed from relative contents: Table S2 from Table S1 means, "
    "Table S5 from Table S4 replicates")
thr = {r[0]: float(r[2]) for r in S2}
s1 = {r[0]: r for r in S1}
s4 = {r[0]: r for r in S4}
s5 = {r[0]: r for r in S5}
s2 = {r[0]: r for r in S2}
for label, getc, gets in (
        ("S2 (means) from S1 (means)",
         lambda comp, c, k: (ms(s1[comp][4 + c]) or (None,))[0],
         lambda comp, c, k: 100.0 if s2[comp][3 + c] == "100" else (ms(s2[comp][3 + c]) or (None,))[0]),
        ("S5 (replicates) from S4 (replicates)",
         lambda comp, c, k: num(s4[comp][3 + 5 * c + k]),
         lambda comp, c, k: num(s5[comp][3 + 5 * c + k]))):
    ratios = []
    for c in range(len(CULT)):
        for k in range(5 if "replicates" in label else 1):
            r = {comp: getc(comp, c, k) / thr[comp] for comp in thr
                 if comp in s1 and getc(comp, c, k) is not None and getc(comp, c, k) > 0}
            mx = max(r.values())
            for comp, x in r.items():
                pub = gets(comp, c, k)
                if pub is not None and pub > 0:
                    ratios.append(x / mx * 100 / pub)
    ratios = np.array(ratios)
    print(f"   {label}: {np.mean(np.abs(ratios - 1) < 0.01) * 100:.1f}% of {len(ratios)} values within 1% "
          f"of Equation (1); median ratio {np.median(ratios):.3f}")

# 5. class totals
obs("Class total rows (e.g. 'Alcohols') against the sum of their compounds")
for t, (rows, first) in (("S1 (means)", (S1, 4)), ("S4 (replicates)", (S4, 3))):
    agree = n = 0
    members = []
    for r in rows:
        if r[0] == "Types":
            members = []
            continue
        if r[0] in ("Monoterpenoids/Sesquiterpenoids", "Benzenoids", "Alcohols", "Aldehydes", "Ketones",
                    "Ethers", "Esters"):
            step = 1 if t.startswith("S1") else 5
            for c in range(len(CULT)):
                for k in range(step):
                    j = first + c * step + k
                    val = lambda x: (ms(x)[0] if ms(x) else None) if t.startswith("S1") else num(x)
                    tot = val(r[j])
                    if tot is None:
                        continue
                    parts = [val(m[j]) for m in members]
                    ssum = sum(p for p in parts if p is not None)
                    n += 1
                    agree += abs(ssum - tot) <= 0.01 * max(abs(tot), 0.01)
            members = []
            continue
        members.append(r)
    print(f"   Table {t}: class total within 1% of the sum of its compounds in {agree} of {n} cells")

# 6. Table S6 recomputed from Table S4
obs("Table S6 (one-way ANOVA, CVs) recomputed from Table S4")
s4rows = {r[0]: r for r in S4}
cols = ["F-value", "N varieties", "Mean (%)", "SD", "CV% (Interspecific)", "B/W CV Ratio"]
hit = {k: 0 for k in cols}
ps, cvs, bws = [], [], []
for r in S6:
    groups = [np.array([float(x) for x in reps(s4rows[r[0]], c)]) for c in range(len(CULT))
              if all(num(x) is not None for x in reps(s4rows[r[0]], c))]
    F, p = stats.f_oneway(*groups)
    means = np.array([g.mean() for g in groups])
    M, SD = means.mean(), means.std(ddof=1)
    cv = SD / M * 100
    bw = cv / np.mean([g.std(ddof=1) / g.mean() * 100 for g in groups])
    calc = {"F-value": round(F, 2), "N varieties": len(groups), "Mean (%)": round(M, 4), "SD": round(SD, 4),
            "CV% (Interspecific)": round(cv, 2), "B/W CV Ratio": round(bw, 2)}
    for k in cols:
        hit[k] += calc[k] == float(r[h6.index(k)])
    ps.append(p)
    cvs.append(float(r[h6.index("CV% (Interspecific)")]))
    bws.append(float(r[h6.index("B/W CV Ratio")]))
print(f"   {len(S6)} compounds: " + ", ".join(f"{k} {v}/{len(S6)}" for k, v in hit.items()))
ps = np.array(ps)
print(f"   p < 0.05: {np.sum(ps < 0.05)} of {len(ps)}; p < 0.001: {np.sum(ps < 0.001)} "
      f"({np.mean(ps < 0.001) * 100:.1f}%); text (3.2): 'all 61 compounds ... (p < 0.05), with 98.4% ... (p < 0.001)'")
print(f"   mean of the CV% column {np.mean(cvs):.2f} (text: 119.74%); mean B/W ratio {np.mean(bws):.2f} (text: 9.23)")
print("   With five values set to the printed mean and SD, these statistics follow from Table S1 alone.")

# 7. both tables start from the same draws
obs("Tables S4 and S5 start from the same normal draws")


def standardised(rows, first_lab, summ, nlab):
    out = []
    for srow, rrow in zip(summ, rows):
        for c in range(len(CULT)):
            text = srow[nlab + c]
            if text.startswith("<") and "±" not in text:
                out.append(None)              # uniform draws: the normal sequences part here
                continue
            p = ms(text)
            if p is None or p[1] == 0:
                continue
            v = np.array([float(x) for x in reps(rrow, c)])
            out.append(((v - v.mean()) / v.std(ddof=1), rrow[0], CULT[c]))
    return out


a = standardised(S4, 3, S1, 4)
b = standardised(S5, 3, S2, 3)
k = 0
while a[k] is not None and b[k] is not None and np.max(np.abs(a[k][0] - b[k][0])) < 0.01:
    k += 1
print(f"   the first {k} normal cells of S4 and of S5 have the same standardised five values "
      f"(within 0.01), e.g. S4 {a[0][1]} {a[0][2]} and S5 {b[0][1]} {b[0][2]}: "
      f"{np.round(a[0][0], 3).tolist()} and {np.round(b[0][0], 3).tolist()}")
nxt = b[k] if b[k] is not None else "a '<0.100' cell (uniform draws)"
print(f"   the run ends at S5 cell {k + 1}: {nxt if isinstance(nxt, str) else nxt[1] + ' ' + nxt[2]}")
