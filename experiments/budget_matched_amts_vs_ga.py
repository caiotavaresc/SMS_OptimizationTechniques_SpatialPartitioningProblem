# -*- coding: utf-8 -*-
"""
Budget-matched sensitivity check for the bi-objective comparison AMTS vs. GA
(Section 6 of the CSUR paper).

Both heuristics had the same maximum budget (8 h = 28,800 s), but most GA runs
stop earlier by their convergence criterion, while in SP and MG every AMTS run
uses the whole budget. To check that this difference does not drive the rHV
comparison, two matched subsets are compared:

* SP and MG: all AMTS runs vs. only the GA runs that also used the full budget
  (elapsed time >= 28,000 s);
* AM and RN: all GA runs vs. only the AMTS runs that ended within the longest
  GA run of the same instance.

Two-sided Wilcoxon rank-sum test and Vargha-Delaney A12 (P[AMTS better]).
Intermediate archives were not recorded, so anytime curves cannot be built.

Usage:  python budget_matched_amts_vs_ga.py --db E:\\sad_reg.db
The database is opened read-only. Output: budget_matched_amts_vs_ga.csv
"""
import argparse, os, sqlite3
import numpy as np
from scipy.stats import mannwhitneyu

BI = '["MIN_ENF_SUS_100K", "MIN_SDC"]'
FULL = 28000.0
STATES = [("Amazonas", "AM", "amts_within_ga"), ("Rio Grande do Norte", "RN", "amts_within_ga"),
          ("São Paulo", "SP", "ga_full_budget"), ("Minas Gerais", "MG", "ga_full_budget")]


def a12(x, y):
    x = np.asarray(x)[:, None]; y = np.asarray(y)[None, :]
    return float(((x > y).sum() + 0.5 * (x == y).sum()) / (x.size * y.size))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--db", required=True); a = ap.parse_args()
    uri = "file:" + os.path.abspath(a.db).replace("\\", "/") + "?mode=ro&immutable=1"
    con = sqlite3.connect(uri, uri=True)
    q = ("SELECT elapsed_time, evaluation_hypervolume_rel FROM Executions "
         "WHERE estado=? AND funcoes_objetivo=? AND tecnica=?")
    rows = []
    for state, sab, mode in STATES:
        g = np.array(con.execute(q, (state, BI, "heur_genetico")).fetchall(), float)
        t = np.array(con.execute(q, (state, BI, "heur_tabu")).fetchall(), float)
        if mode == "ga_full_budget":
            T, G, lim = t[:, 1], g[g[:, 0] >= FULL, 1], FULL
        else:
            lim = g[:, 0].max(); T, G = t[t[:, 0] <= lim, 1], g[:, 1]
        p = float(mannwhitneyu(T, G, alternative="two-sided").pvalue)
        rows.append(dict(state=sab, subset=mode, time_threshold_s=round(lim, 1), n_amts=len(T), n_ga=len(G),
                         med_rhv_amts=float(np.median(T)), med_rhv_ga=float(np.median(G)), a12=a12(T, G), p=p,
                         ga_median_time_s=float(np.median(g[:, 0])), amts_median_time_s=float(np.median(t[:, 0]))))
    con.close()
    out = os.path.splitext(os.path.abspath(__file__))[0] + ".csv"
    with open(out, "w", encoding="utf-8") as f:
        f.write(";".join(rows[0].keys()) + "\n")
        for r in rows:
            f.write(";".join(str(v) for v in r.values()) + "\n")
    for r in rows:
        print(r)


if __name__ == "__main__":
    main()
