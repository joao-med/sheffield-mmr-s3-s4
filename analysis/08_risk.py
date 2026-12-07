import pandas as pd, numpy as np, pathlib, sys, statsmodels.api as sm
M = pathlib.Path(sys.argv[1]); R = M/"data"/"raw"; O = M/"results"
P = pd.read_csv(O/"study2_practice_table.csv", index_col=0)
f = pd.read_csv(R/"fingertips_93926.csv"); f = f[f["Parent Code"].eq("E38000146") & f["Time period"].eq("2024/25")].drop_duplicates("Area Code").set_index("Area Code")
P["vacc"] = f["Count"]; P["n"] = f["Denominator"]; P = P[(P.n >= 30)].dropna(subset=["vacc", "income_dep"]); P["unvacc"] = P.n - P.vacc
tot_unv, tot_n = P.unvacc.sum(), P.n.sum(); print("practices", len(P), "children", int(tot_n), "unvaccinated", int(tot_unv), "overall risk %", round(tot_unv/tot_n*100, 1))
rows = []
for v, lab in [("income_dep", "Income deprivation"), ("pct_black", "% Black"), ("pct_minority", "% non-White-British"), ("pct_hh_no_english_adult", "% households no English adult"), ("pct_muslim", "% Muslim")]:
    d = P.copy(); d["q"] = pd.qcut(d[v], 5, labels=[1, 2, 3, 4, 5]).astype(int)
    X = pd.get_dummies(d.q, prefix="Q", drop_first=True).astype(float); X = sm.add_constant(X)
    m = sm.GLM(d.unvacc, X, family=sm.families.Poisson(), offset=np.log(d.n)).fit(cov_type="HC1")
    g = d.groupby("q").agg(n=("n", "sum"), unv=("unvacc", "sum")); g["risk"] = g.unv/g.n*100
    ref = g.loc[1, "risk"]
    for q in range(1, 6):
        rr, lo, hi = (1, np.nan, np.nan) if q == 1 else (np.exp(m.params[f"Q_{q}"]), *np.exp(m.conf_int().loc[f"Q_{q}"]))
        rows.append((lab, q, int(g.loc[q, "n"]), round(g.loc[q, "risk"], 1), round(g.loc[q, "risk"]-ref, 1), round(rr, 2), round(lo, 2), round(hi, 2)))
    excess = tot_unv - tot_n*ref/100; rows.append((lab, "excess", int(round(excess)), round(excess/tot_unv*100, 1), np.nan, np.nan, np.nan, np.nan))
T = pd.DataFrame(rows, columns=["exposure", "quintile", "children", "risk_unvaccinated_%", "risk_diff_pp", "RR_vs_Q1", "RR_lo", "RR_hi"]); T.to_csv(O/"study2_risk_measures.csv", index=False); print(T.to_string(index=False))
# adjusted RR per 5 pp for % Black and per 0.1 for income, mutually adjusted
for cols, lab in [(["income_dep"], "income only"), (["income_dep", "pct_black"], "income + % Black"), (["income_dep", "pct_hh_no_english_adult"], "income + % no-English households")]:
    X = sm.add_constant(P[cols]); m = sm.GLM(P.unvacc, X, family=sm.families.Poisson(), offset=np.log(P.n)).fit(cov_type="HC1")
    print(lab, {c: (round(np.exp(m.params[c]*(0.1 if c == "income_dep" else 5 if c == "pct_black" else 5)), 2), tuple(np.round(np.exp(m.conf_int().loc[c]*(0.1 if c == "income_dep" else 5)), 2))) for c in cols})
