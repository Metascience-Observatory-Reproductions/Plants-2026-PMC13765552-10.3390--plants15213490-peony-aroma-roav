"""Regenerate Supplementary Tables S4 and S5 from Tables S1 and S2 and compare every cell.

NumPy only. For each table: seed NumPy's legacy Mersenne Twister with 42, walk the summary
table (S1 for S4, S2 for S5) row by row and cultivar by cultivar, and make five replicates
per cell:
  "mean±SD" (SD > 0)  five normal draws, standardised (mean 0, SD 1 with ddof=1), then
                      mean + SD * z
  "mean±0.000"        the mean five times, no draws
  "<0.100"            five uniform draws on [0, 0.099)
  a plain number      the number five times (ROAV 100; "Types" counts), no draws
  anything else       "-" five times ("-", "--", "<0.100±0.027"), no draws
A generated value counts as reproduced when, rounded to 6 decimals as printed, it equals the
published value rounded to 6 decimals (three cells are stored in the .xlsx with 17 significant
digits, e.g. 0.19975300000000001, one unit in the last place away from 0.199753). Writes compare.csv; exits 1 on any mismatch.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SEED = 42
LT_SCALE = 0.099          # "<0.100" cells: uniform on [0, 0.099)


def col_letter(j):        # 0-based column index -> Excel letters
    s = ""
    j += 1
    while j:
        j, r = divmod(j - 1, 26)
        s = chr(65 + r) + s
    return s


def read(name):
    return list(csv.reader(open(HERE / name, encoding="utf-8")))


STREAM = np.random.RandomState(SEED).random_sample(20000)   # bookkeeping: stream of doubles


def position(rs):
    """0-based index, in the stream of doubles, of the next uniform draw (bookkeeping only)."""
    peek = np.random.RandomState()
    peek.set_state(rs.get_state())
    hits = np.flatnonzero(STREAM == peek.random_sample())
    return int(hits[0])


def replay(summary_csv, n_label_summary, published_csv, n_label_pub, table, first_row):
    summ = read(summary_csv)
    pub = read(published_csv)
    cultivars = summ[0][n_label_summary:]
    assert len(summ) == len(pub), (summary_csv, published_csv)
    rs = np.random.RandomState(SEED)
    out = []
    for i, (srow, prow) in enumerate(zip(summ[1:], pub[1:])):
        assert srow[0] == prow[0], (srow[0], prow[0])
        excel_row = first_row + i
        for c, cult in enumerate(cultivars):
            text = srow[n_label_summary + c].strip()
            pos = ""
            if text.startswith("<") and "±" not in text:
                kind = "uniform"
                pos = position(rs)
                gen = list(rs.uniform(0, LT_SCALE, 5))
            elif "±" in text and not text.startswith("<"):
                mean, sd = (float(t) for t in text.split("±"))
                if sd == 0:
                    kind, gen = "constant", [mean] * 5
                else:
                    kind = "normal"
                    z = rs.normal(0, 1, 5)
                    z = (z - z.mean()) / z.std(ddof=1)
                    gen = list(mean + sd * z)
            elif text.replace(".", "", 1).isdigit():
                kind, gen = "constant", [float(text)] * 5
            else:
                kind, gen = "blank", ["-"] * 5
            for k in range(5):
                j = n_label_pub + 5 * c + k
                p = prow[j]
                g = gen[k]
                rec = {"table": table, "cell": f"{col_letter(j)}{excel_row}", "row": srow[0],
                       "cultivar": cult, "replicate": f"N{k + 1}", "summary_cell": text, "kind": kind,
                       "uniform_position": "" if pos == "" else pos + k, "published": p}
                if isinstance(g, str):
                    rec.update(generated=g, diff="", ok=(p == g))
                else:
                    pv = float(p)
                    d = pv - g
                    rec.update(generated=repr(float(g)), diff="0" if d == 0 else f"{d:.2e}",
                               ok=(round(float(g), 6) == round(pv, 6)))
                out.append(rec)
    return out


rows = (replay("table_S1_summary.csv", 4, "table_S4_replicates.csv", 3, "S4", 4)
        + replay("table_S2_summary.csv", 3, "table_S5_replicates.csv", 3, "S5", 4))
fields = ["table", "cell", "row", "cultivar", "replicate", "summary_cell", "kind", "uniform_position",
          "published", "generated", "diff"]
with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fields, extrasaction="ignore")
    w.writeheader()
    w.writerows(rows)

total_ok = total_n = 0
for table, src in (("S4", "S1"), ("S5", "S2")):
    t = [r for r in rows if r["table"] == table]
    print(f"Table {table} (from Table {src}): {len(t)} cells")
    for kind, what in (("normal", "normal draws, scaled to the printed mean and SD"),
                       ("uniform", "uniform draws on [0, 0.099) for '<0.100'"),
                       ("constant", "constants: ROAV 100, SD 0.000, compound counts"),
                       ("blank", "'-' cells")):
        k = [r for r in t if r["kind"] == kind]
        if k:
            print(f"  {sum(r['ok'] for r in k):5d} of {len(k):5d} {what}")
    gen = [r for r in t if r["kind"] in ("normal", "uniform")]
    total_ok += sum(r["ok"] for r in gen)
    total_n += len(gen)
    other = [r for r in t if r["kind"] not in ("normal", "uniform")]
    if not all(r["ok"] for r in other):
        total_n += 1                          # a constant or '-' cell that differs fails the run
mt = [r for r in rows if r["table"] == "S5" and r["row"] == "m-Cymene" and r["uniform_position"] != ""
      and r["cultivar"] in ("THFX", "TSHX", "XTG", "YFCY", "YZXY", "ZSF")]
print(f"\nS5 m-Cymene, THFX-ZSF (the screen's block): uniform draws "
      f"{mt[0]['uniform_position']}-{mt[-1]['uniform_position']}, {sum(r['ok'] for r in mt)} of {len(mt)} reproduced")
print(f"\n{total_ok} of {total_n} generated cells reproduced (NumPy RandomState(42), Tables S4 and S5).")
sys.exit(0 if total_ok == total_n else 1)
