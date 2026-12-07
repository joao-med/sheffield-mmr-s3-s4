import pandas as pd, numpy as np, pathlib, sys, statsmodels.api as sm
M = pathlib.Path(sys.argv[1]); R = M/"data"/"raw"; O = M/"results"
# ---- A. Sheffield LA-level: children with incomplete MMR by age 5, stacked 5-year-old cohorts ----
a = pd.read_csv(R/"fingertips_30311.csv"); a = a[a["Area Name"].eq("Sheffield") & a["Category Type"].isna()].drop_duplicates("Time period").set_index("Time period")[["Count", "Denominator"]]
a["incomplete"] = a.Denominator - a.Count; a["risk_%"] = a.incomplete/a.Denominator*100; a.round(1).to_csv(O/"allchildren_la_cohorts.csv"); print(a.round(1).to_string())
for lab, yrs in [("cohorts reaching age 5 in 2013/14-2024/25 (aged about 5-16 now)", [f"{y}/{str(y+1)[2:]}" for y in range(2013, 2025)]), ("2021/22-2024/25", ["2021/22", "2022/23", "2023/24", "2024/25"])]:
    s = a.loc[yrs]; print(lab, "children", int(s.Denominator.sum()), "incomplete", int(s.incomplete.sum()), "risk %", round(s.incomplete.sum()/s.Denominator.sum()*100, 1))
# ---- B. practice level, pooled 2021/22-2024/25 ----
P = pd.read_csv(O/"study2_practice_table.csv", index_col=0)
def pooled(i):
    f = pd.read_csv(R/f"fingertips_{i}.csv"); f = f[f["Parent Code"].eq("E38000146")].drop_duplicates(["Area Code", "Time period"])
    g = f.groupby("Area Code").agg(vacc=("Count", "sum"), n=("Denominator", "sum"), yrs=("Time period", "nunique")); g["unvacc"] = g.n - g.vacc; return g
rows = []; vars_ = [("income_dep", "Income deprivation"), ("pct_black", "% Black"), ("pct_hh_no_english_adult", "% households no English adult"), ("pct_muslim", "% Muslim")]
for i, lab in [(93925, "MMR1 by 18 months, 4 cohorts"), (93926, "2 MMR + booster at 5y, 4 cohorts")]:
    G = pooled(i).join(P[[v for v, _ in vars_]]); G = G[(G.n >= 120) & (G.yrs == 4)].dropna(); tot = G.unvacc.sum()/G.n.sum()
    print(lab, "practices", len(G), "children", int(G.n.sum()), "not vaccinated", int(G.unvacc.sum()), "risk %", round(tot*100, 1))
    for v, vl in vars_:
        d = G.copy(); d["q"] = pd.qcut(d[v], 5, labels=[1, 2, 3, 4, 5]).astype(int)
        X = sm.add_constant(pd.get_dummies(d.q, prefix="Q", drop_first=True).astype(float)); m = sm.GLM(d.unvacc, X, family=sm.families.Poisson(), offset=np.log(d.n)).fit(cov_type="HC1")
        gq = d.groupby("q").agg(n=("n", "sum"), u=("unvacc", "sum")); gq["r"] = gq.u/gq.n*100; ref = gq.loc[1, "r"]
        for q in (1, 5):
            rr, lo, hi = (1, np.nan, np.nan) if q == 1 else (np.exp(m.params["Q_5"]), *np.exp(m.conf_int().loc["Q_5"]))
            rows.append((lab, vl, q, int(gq.loc[q, "n"]), round(gq.loc[q, "r"], 1), round(gq.loc[q, "r"]-ref, 1), round(rr, 2), round(lo, 2), round(hi, 2)))
        ex = G.unvacc.sum() - G.n.sum()*ref/100; rows.append((lab, vl, "excess", int(round(ex)), round(ex/G.unvacc.sum()*100, 1), np.nan, np.nan, np.nan, np.nan))
T = pd.DataFrame(rows, columns=["outcome", "exposure", "quintile", "children", "risk_%", "RD_pp", "RR", "lo", "hi"]); T.to_csv(O/"allchildren_risk_measures.csv", index=False); print(T.to_string(index=False))
