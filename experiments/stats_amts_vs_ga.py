# -*- coding: utf-8 -*-
"""
Statistical comparison AMTS (heur_tabu) vs. GA (heur_genetico) for the
empirical illustration of the CSUR systematic mapping (Section 6).

Problems: f1 = MIN_SDC, f2 = MIN_ENF_SUS_100K (single-objective) and
(f1, f2) bi-objective, for the seven states of the study.

Design
------
* Each heuristic was run once per configuration of a full-factorial
  parameter grid (GA: 64 configurations; AMTS: 72, or 36 for RR/AP/AC).
  No configuration was selected from these results: every configuration
  enters the sample, so each sample reflects parameter sensitivity plus
  stochastic variation.
* The GA and AMTS samples come from different grids -> unpaired, two-sided
  Wilcoxon rank-sum (Mann-Whitney U) test per instance, Holm correction
  within each indicator family, Vargha-Delaney A12 effect size
  (P[AMTS better than GA]) and the median difference (AMTS - GA) with a
  bootstrap 95% CI.
* Indicators
    - single-objective: IGD+ against the best-known value. For one
      objective IGD+ is a monotone transformation of the objective value,
      so the rank-based test is equivalent to testing the raw objective
      values (the reference only rescales them).
    - bi-objective: relative hypervolume (rHV, primary) and IGD+.
      rHV = HV(run) / HV(reference); the reference enters only as a
      per-instance constant, so the ranking of runs does not depend on
      which method contributed the reference points.
    - bi-objective hold-out IGD+ (AM, RN, SP, MG): configurations of each
      heuristic are split at random (seed 2026) into two folds; each fold
      is evaluated against a reference front built from all exact/hybrid
      runs plus the *other* fold only, so no evaluated run contributes to
      its own reference.

Usage
-----
    pip install numpy scipy
    python stats_amts_vs_ga.py --db E:\\sad_reg.db

The database is opened read-only (immutable). Outputs, next to this script:
stats_amts_vs_ga.csv (all instances) and stats_amts_vs_ga_table.tex.
"""
import argparse, json, math, os, sqlite3
import numpy as np
from scipy.stats import mannwhitneyu

STATES = [("Roraima", "RR"), ("Amapá", "AP"), ("Acre", "AC"), ("Amazonas", "AM"),
          ("Rio Grande do Norte", "RN"), ("São Paulo", "SP"), ("Minas Gerais", "MG")]
PROBLEMS = [("f_1", '["MIN_SDC"]'), ("f_2", '["MIN_ENF_SUS_100K"]'),
            ("(f_1,f_2)", '["MIN_ENF_SUS_100K", "MIN_SDC"]')]
TECH = {"heur_tabu": "AMTS", "heur_genetico": "GA"}
HOLDOUT_STATES = {"AM", "RN", "SP", "MG"}   # RR, AP, AC use the exact (enumerated) front
SEED = 2026


def connect(db):
    uri = "file:" + os.path.abspath(db).replace("\\", "/") + "?mode=ro&immutable=1"
    return sqlite3.connect(uri, uri=True)


def a12(x, y):
    x = np.asarray(x)[:, None]; y = np.asarray(y)[None, :]
    return float(((x > y).sum() + 0.5 * (x == y).sum()) / (x.size * y.size))


def boot_median_diff(x, y, B=10000, seed=1):
    rng = np.random.default_rng(seed); x = np.asarray(x); y = np.asarray(y)
    d = np.median(rng.choice(x, (B, x.size)), 1) - np.median(rng.choice(y, (B, y.size)), 1)
    return float(np.median(x) - np.median(y)), float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))


def holm(p):
    p = np.asarray(p, float); o = np.argsort(p); m = len(p); adj = np.empty(m); run = 0.0
    for r, i in enumerate(o):
        run = max(run, (m - r) * p[i]); adj[i] = min(1.0, run)
    return adj


def nondominated(A):
    A = np.unique(A, axis=0); A = A[np.lexsort((A[:, 1], A[:, 0]))]
    keep, best = [], np.inf
    for a in A:
        if a[1] < best:
            keep.append(a); best = a[1]
    return np.array(keep)


def igd_plus(R, S):
    if len(S) == 0:
        return math.inf
    d = np.maximum(S[None, :, :] - R[:, None, :], 0.0)
    return float(np.sqrt((d ** 2).sum(2)).min(1).mean())


def holdout_igd(con, state):
    """Hold-out IGD+ for the bi-objective problem (same normalization as the paper)."""
    funcs = PROBLEMS[2][1]
    ex = con.execute("SELECT execution_id, tecnica, pareto_set FROM Executions "
                     "WHERE estado=? AND funcoes_objetivo=?", (state, funcs)).fetchall()
    P, tec = {}, {}
    for i, t, ps in ex:
        sols = json.loads(ps) if ps else []
        P[i] = np.array([[s["fitness"]["f1"], s["fitness"]["f2"]] for s in sols], float).reshape(-1, 2)
        tec[i] = t
    allp = np.vstack([v for v in P.values() if len(v)])
    mn, mx = allp.min(0), allp.max(0)          # global min-max over all executions
    N = {i: (v - mn) / (mx - mn) for i, v in P.items()}
    full = nondominated(np.vstack([v for v in N.values() if len(v)]))
    fset = set(map(tuple, full))
    contrib = {}
    for t in set(tec.values()):
        pts = set()
        for i in P:
            if tec[i] == t and len(N[i]):
                pts |= set(map(tuple, N[i])) & fset
        contrib[t] = len(pts)
    heur = [i for i in P if tec[i] in TECH]
    other = [i for i in P if i not in heur]
    rng = np.random.default_rng(SEED); fold = {}
    for t in TECH:
        ids = sorted(i for i in heur if tec[i] == t); rng.shuffle(ids)
        for j, i in enumerate(ids):
            fold[i] = j % 2
    out = {"AMTS": [], "GA": []}
    for k in (0, 1):
        R = nondominated(np.vstack([N[i] for i in other + [i for i in heur if fold[i] != k] if len(N[i])]))
        for i in heur:
            if fold[i] == k:
                v = igd_plus(R, N[i])
                if math.isfinite(v):
                    out[TECH[tec[i]]].append(v)
    return out, contrib, len(full)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    a = ap.parse_args()
    con = connect(a.db)

    tests = []   # (family, problem, state, indicator, x_amts, y_ga, better)
    contribs = {}
    for state, sab in STATES:
        for plab, funcs in PROBLEMS:
            ids = con.execute("SELECT execution_id, tecnica FROM Executions WHERE estado=? AND "
                              "funcoes_objetivo=? AND tecnica IN ('heur_tabu','heur_genetico')",
                              (state, funcs)).fetchall()
            v = {"AMTS": {"igd": [], "hv": []}, "GA": {"igd": [], "hv": []}}
            for i, t in ids:
                igd, hvr = con.execute("SELECT evaluation_igd_modified, evaluation_hypervolume_rel "
                                       "FROM Executions WHERE execution_id=?", (i,)).fetchone()
                if igd is not None and math.isfinite(igd):
                    v[TECH[t]]["igd"].append(igd)
                if hvr is not None:
                    v[TECH[t]]["hv"].append(hvr)
            if plab != "(f_1,f_2)":
                tests.append(("IGD+ (single)", plab, sab, "IGD+", v["AMTS"]["igd"], v["GA"]["igd"], "less"))
            else:
                tests.append(("rHV (bi)", plab, sab, "rHV", v["AMTS"]["hv"], v["GA"]["hv"], "greater"))
                tests.append(("IGD+ (bi)", plab, sab, "IGD+", v["AMTS"]["igd"], v["GA"]["igd"], "less"))
                if sab in HOLDOUT_STATES:
                    ho, contrib, nfront = holdout_igd(con, state)
                    contribs[sab] = (contrib, nfront)
                    tests.append(("IGD+ hold-out (bi)", plab, sab, "IGD+ (hold-out)", ho["AMTS"], ho["GA"], "less"))
    con.close()

    rows = []
    for fam, plab, sab, ind, x, y, better in tests:
        x = np.asarray(x, float); y = np.asarray(y, float)
        allsame = np.all(np.concatenate([x, y]) == x[0])
        p = 1.0 if allsame else float(mannwhitneyu(x, y, alternative="two-sided").pvalue)
        md, lo, hi = boot_median_diff(x, y)
        eff = a12(x, y) if better == "greater" else a12(y, x)
        rows.append(dict(family=fam, problem=plab, state=sab, indicator=ind, n_amts=len(x), n_ga=len(y),
                         med_amts=float(np.median(x)), med_ga=float(np.median(y)), diff=md, ci_lo=lo, ci_hi=hi,
                         a12=eff, p=p))
    for fam in dict.fromkeys(r["family"] for r in rows):
        sub = [r for r in rows if r["family"] == fam]
        for r, pa in zip(sub, holm([r["p"] for r in sub])):
            r["p_holm"] = float(pa)

    base = os.path.splitext(os.path.abspath(__file__))[0]
    with open(base + ".csv", "w", encoding="utf-8") as f:
        f.write(";".join(rows[0].keys()) + "\n")
        for r in rows:
            f.write(";".join(str(v) for v in r.values()) + "\n")

    # Compact table (medium and large instances), as in the paper:
    # cell = median AMTS / median GA (A12), "n.s." when p_Holm >= 0.05
    big = ["AM", "RN", "SP", "MG"]
    lines = [("$f_1$", "f_1", "IGD+", "IGD$^+$"), ("$f_2$", "f_2", "IGD+", "IGD$^+$"),
             ("\\multirow{3}{*}{$(f_1, f_2)$}", "(f_1,f_2)", "rHV", "rHV"),
             ("", "(f_1,f_2)", "IGD+", "IGD$^+$"),
             ("", "(f_1,f_2)", "IGD+ (hold-out)", "IGD$^+$ (hold-out)")]
    idx = {(r["problem"], r["indicator"], r["state"]): r for r in rows}
    with open(base + "_table.tex", "w", encoding="utf-8") as f:
        f.write("\\begin{tabular}{llcccc}\n\\toprule\n"
                "\\textbf{Problem} & \\textbf{Indicator} & " + " & ".join(f"\\textbf{{{s}}}" for s in big) + " \\\\\n\\midrule\n")
        for n, (pl, prob, ind, il) in enumerate(lines):
            if n == 2:
                f.write("\\midrule\n")
            cells = []
            for s in big:
                r = idx[(prob, ind, s)]
                ns = ", n.s." if r["p_holm"] >= 0.05 else ""
                cells.append(f"{r['med_amts']:.3f} / {r['med_ga']:.3f} ({r['a12']:.2f}{ns})")
            f.write(f"{pl} & {il} & " + " & ".join(cells) + " \\\\\n")
        f.write("\\bottomrule\n\\end{tabular}\n")

    for r in rows:
        print(f"{r['problem']:10}{r['state']:3} {r['indicator']:16} nA={r['n_amts']:2} nG={r['n_ga']:2} "
              f"medA={r['med_amts']:.3f} medG={r['med_ga']:.3f} d={r['diff']:+.3f} [{r['ci_lo']:+.3f},{r['ci_hi']:+.3f}] "
              f"A12={r['a12']:.2f} pHolm={r['p_holm']:.2e}")
    print("\nReference-front contributions (bi-objective, distinct points):")
    for s, (c, n) in contribs.items():
        print(f"  {s}: front size {n}; " + ", ".join(f"{k}={v}" for k, v in sorted(c.items())))
    print(f"\nFiles: {base}.csv, {base}_table.tex")


if __name__ == "__main__":
    main()
