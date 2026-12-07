import pandas as pd, numpy as np, pathlib, sys
from scipy.stats import spearmanr
import statsmodels.api as sm
M = pathlib.Path(sys.argv[1]); R = M/"data"/"raw"; O = M/"results"
# ---------- LSOA table (Sheffield) ----------
im = pd.read_csv(R/"imd2025_lsoa.csv"); im = im[im["Local Authority District name (2024)"].eq("Sheffield")]
L = im[["LSOA code (2021)", "LSOA name (2021)", "Index of Multiple Deprivation (IMD) Score", "Income Score (rate)"]].copy()
L.columns = ["lsoa", "name", "imd", "income_dep"]; L = L.set_index("lsoa")
def pct(key, groups, num_fn=None, tot="Total"):
    d = pd.read_csv(R/f"census_{key}.csv"); col = [c for c in d.columns if c.startswith("C2021") and c.endswith("NAME")][0]
    p = d.pivot_table(index="GEOGRAPHY_CODE", columns=col, values="OBS_VALUE", aggfunc="first")
    t = p[[c for c in p.columns if c.startswith(tot)][0]]
    return p, t
p, t = pct("ethnic", None)
E_ = "Black, Black British, Black Welsh, Caribbean or African"
L["pct_white_british"] = p["White: English, Welsh, Scottish, Northern Irish or British"]/t*100
L["pct_minority"] = 100 - L["pct_white_british"]
L["pct_pakistani"] = p["Asian, Asian British or Asian Welsh: Pakistani"]/t*100
L["pct_bangladeshi"] = p["Asian, Asian British or Asian Welsh: Bangladeshi"]/t*100
L["pct_black"] = p[E_]/t*100
L["pct_black_african"] = p[E_+": African"]/t*100
L["pct_black_caribbean"] = p[E_+": Caribbean"]/t*100
L["pct_roma_traveller"] = (p["White: Roma"]+p["White: Gypsy or Irish Traveller"])/t*100
L["pct_other_white"] = p["White: Other White"]/t*100
L["pct_arab"] = p["Other ethnic group: Arab"]/t*100
p, t = pct("religion", None)
L["pct_muslim"] = p["Muslim"]/t*100; L["pct_jewish"] = p["Jewish"]/t*100; L["pct_christian"] = p["Christian"]/t*100; L["pct_no_religion"] = p["No religion"]/t*100
p, t = pct("language", None)
L["pct_hh_no_english_adult"] = (p[[c for c in p.columns if c.startswith("No ")]].sum(axis=1))/t*100
p, t = pct("tenure", None)
L["pct_social_rent"] = p["Social rented"]/t*100; L["pct_private_rent"] = p["Private rented"]/t*100
p, t = pct("age5", None)
L["pop"] = t; L["under5"] = p["Aged 4 years and under"]
L = L.dropna(subset=["imd"])
L.round(2).to_csv(O/"study2_lsoa_table.csv")
# ---------- practice exposure ----------
g = pd.read_csv(R/"gp_lsoa_all.csv"); 
def outcome(i):
    d = pd.read_csv(R/f"fingertips_{i}.csv"); d = d[d["Parent Code"].eq("E38000146") & d["Time period"].eq("2024/25")]
    return d.drop_duplicates("Area Code").set_index("Area Code")[["Area Name", "Value", "Denominator"]]
o2 = outcome(93926).rename(columns={"Value": "mmr2_booster", "Denominator": "den2"}); o1 = outcome(93925)[["Value", "Denominator"]].rename(columns={"Value": "mmr1_18m", "Denominator": "den1"})
P = o2.join(o1)
g = g[g.PRACTICE_CODE.isin(P.index)]
tot = g.groupby("PRACTICE_CODE").NUMBER_OF_PATIENTS.sum()
gs = g[g.LSOA_CODE.isin(L.index)].copy()
P["list_size"] = tot; P["share_in_sheffield_lsoas"] = gs.groupby("PRACTICE_CODE").NUMBER_OF_PATIENTS.sum()/tot*100
vars_ = [c for c in L.columns if c not in ("name", "pop", "under5")]
def catch(weight_col):
    w = gs.merge(L, left_on="LSOA_CODE", right_index=True)
    w["w"] = w.NUMBER_OF_PATIENTS * (w["under5"]/w["pop"] if weight_col == "u5" else 1)
    return w.groupby("PRACTICE_CODE").apply(lambda x: pd.Series({v: np.average(x[v], weights=x["w"]) for v in vars_}), include_groups=False)
C = catch("all"); P = P.join(C); P.round(2).to_csv(O/"study2_practice_table.csv")
C5 = catch("u5"); C5.round(2).to_csv(O/"study2_practice_exposures_u5weighted.csv")
P = P.dropna(subset=["mmr2_booster", "imd"]); P["dropoff"] = P["mmr1_18m"] - P["mmr2_booster"]
print("practices", len(P), "median share of list in Sheffield LSOAs", round(P.share_in_sheffield_lsoas.median(), 1))
big = P[P.den2 >= 30]; print("practices with denominator >= 30:", len(big))
# ---------- tables ----------
rows = []
for v in vars_:
    for outc in ("mmr2_booster", "mmr1_18m", "dropoff"):
        d = big.dropna(subset=[v, outc]); r, pv = spearmanr(d[v], d[outc])
        rows.append((v, outc, len(d), round(r, 2), round(pv, 3), round(spearmanr(C5.loc[d.index, v], d[outc])[0], 2)))
S = pd.DataFrame(rows, columns=["exposure", "outcome", "n", "spearman", "p", "spearman_u5weighted"]); S.to_csv(O/"study2_spearman.csv", index=False)
print(S[S.outcome == "mmr2_booster"].sort_values("spearman").to_string(index=False))
# quintiles of income deprivation
big = big.copy(); big["q"] = pd.qcut(big["income_dep"], 5, labels=["Q1 least deprived", "Q2", "Q3", "Q4", "Q5 most deprived"])
def wm(x, c): return np.average(x[c], weights=x["den2"])
Q = big.groupby("q", observed=True).apply(lambda x: pd.Series({"practices": len(x), "children(den)": x.den2.sum(), "MMR2+booster %": wm(x, "mmr2_booster"), "MMR1 by 18m %": np.average(x["mmr1_18m"], weights=x["den1"]), "dropoff pp": wm(x, "dropoff"), "% minority": wm(x, "pct_minority")}), include_groups=False)
print(Q.round(1).to_string()); Q.round(1).to_csv(O/"study2_income_quintiles.csv")
# slope index of inequality (weighted by denominator, ridit of income deprivation)
big = big.sort_values("income_dep", ascending=False)  # most deprived first
cum = big.den2.cumsum(); big["ridit"] = (cum - big.den2/2)/big.den2.sum()
m = sm.WLS(big.mmr2_booster, sm.add_constant(big.ridit), weights=big.den2).fit()
print("SII MMR2+booster (ridit 0=most deprived .. 1=least):", round(m.params["ridit"], 1), "pp, 95% CI", m.conf_int().loc["ridit"].round(1).tolist())
# regressions: income_dep + one variable at a time
reg = []
for v in [x for x in vars_ if x not in ("income_dep", "imd")]:
    d = big.dropna(subset=[v]); X = sm.add_constant(d[["income_dep", v]]); r = sm.WLS(d.mmr2_booster, X, weights=d.den2).fit()
    reg.append((v, round(r.params[v], 3), round(r.pvalues[v], 3), round(r.params["income_dep"], 3), round(r.rsquared, 2)))
m0 = sm.WLS(big.mmr2_booster, sm.add_constant(big[["income_dep"]]), weights=big.den2).fit()
print("income_dep alone: coef", round(m0.params["income_dep"], 3), "p", round(m0.pvalues["income_dep"], 4), "R2", round(m0.rsquared, 2))
R2 = pd.DataFrame(reg, columns=["added_variable", "coef", "p", "income_dep_coef", "R2"]); R2.to_csv(O/"study2_regressions.csv", index=False); print(R2.to_string(index=False))
# collinearity among exposures at LSOA level
print(L[["income_dep", "pct_minority", "pct_black", "pct_pakistani", "pct_muslim", "pct_hh_no_english_adult", "pct_social_rent"]].corr(method="spearman").round(2).to_string())
