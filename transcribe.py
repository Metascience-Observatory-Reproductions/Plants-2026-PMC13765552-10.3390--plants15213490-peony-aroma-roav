"""Transcribe Supplementary Tables S1, S2, S4 and S5 into CSV (needs openpyxl; run once).

Reads the authors' spreadsheets from sources/supplementary/ (the supplementary zip
plants-15-03490-s001.zip, not committed) and writes, cell for cell and in sheet order:

  table_S1_summary.csv     S1: relative content (%) per cultivar, printed as "mean±SD"
  table_S2_summary.csv     S2: ROAV per cultivar, printed as "mean±SD"
  table_S4_replicates.csv  S4: replicate-level relative contents, N1-N5 per cultivar
  table_S5_replicates.csv  S5: replicate-level ROAV values, N1-N5 per cultivar
  table_S6_anova.csv       S6: one-way ANOVA and CVs per compound

Numbers are written as Python repr() of the value stored in the .xlsx; text as it stands.
Column names are the sheets' own headers; replicate columns are "<cultivar> <N1..N5>".
"""

import csv
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
SRC = HERE / "sources" / "supplementary"


def cell(v):
    if v is None:
        return ""
    if isinstance(v, float):
        return repr(v)
    return str(v)


def sheet_rows(name):
    ws = openpyxl.load_workbook(SRC / name).active
    return [[c.value for c in r] for r in ws.iter_rows()]


def summary(name, out, n_label_cols, header_row, cultivar_row):
    rows = sheet_rows(name)
    head = [cell(x) for x in rows[header_row][:n_label_cols]]
    cultivars = [c for c in rows[cultivar_row][n_label_cols:] if c not in (None, "")]
    with open(HERE / out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(head + cultivars)
        for r in rows[cultivar_row + 1:]:
            if r[0] in (None, ""):
                continue
            w.writerow([cell(x) for x in r[:n_label_cols + len(cultivars)]])
    return len(cultivars)


def replicates(name, out, n_label_cols):
    rows = sheet_rows(name)
    # S5 has its label headers on the N1-N5 row, S4 on the cultivar row
    head = [cell(rows[2][k]) or cell(rows[1][k]) for k in range(n_label_cols)]
    cols, cur = [], None
    for j in range(n_label_cols, len(rows[2])):
        if rows[1][j] not in (None, ""):
            cur = rows[1][j]
        if rows[2][j] not in (None, ""):
            cols.append((j, f"{cur} {rows[2][j]}"))
    with open(HERE / out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(head + [c for _, c in cols])
        for r in rows[3:]:
            if r[0] in (None, ""):
                continue
            w.writerow([cell(x) for x in r[:n_label_cols]] + [cell(r[j]) for j, _ in cols])
    return len(cols)


def anova(name, out):
    rows = sheet_rows(name)
    with open(HERE / out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        for r in rows[1:]:
            if r[0] in (None, ""):
                continue
            w.writerow([cell(x) for x in r[:9]])
    return len(rows) - 2


if __name__ == "__main__":
    # S1: title, header (Compound, RI, RI, CAS, "relative contents ..."), cultivar codes, data
    print("S1", summary("Supplementary Table S1.xlsx", "table_S1_summary.csv", 4, 1, 2), "cultivars")
    # S2: title, header (Aromatic constituents, Aroma Profile, Odour threshold, ROAV), cultivar codes, data
    print("S2", summary("Supplementary Table S2.xlsx", "table_S2_summary.csv", 3, 1, 2), "cultivars")
    print("S4", replicates("Supplementary Table S4 .xlsx", "table_S4_replicates.csv", 3), "replicate columns")
    print("S5", replicates("Supplementary Table S5 .xlsx", "table_S5_replicates.csv", 3), "replicate columns")
    print("S6", anova("Supplementary Table S6 .xlsx", "table_S6_anova.csv"), "compounds")
