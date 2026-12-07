import pandas as pd, numpy as np, pathlib, sys, statsmodels.api as sm
from scipy.stats import spearmanr
M = pathlib.Path(sys.argv[1]); R = M/"data"/"raw"; O = M/"results"
x = pd.read_excel(R/"ons_income_fye2023.xlsx", sheet_name="Net annual income", header=3)
x.columns = ["msoa", "mname", "la", "laname", "r", "rn", "income", "ucl", "lcl", "ci"]
inc = x[x.laname.eq("Sheffield")].set_index("mname").income
L = pd.read_csv(O/"study2_lsoa_table.csv").set_index("lsoa"); L["net_income"] = L["name"].str[:-1].map(inc)
assert L.net_income.notna().all()  # all 343 LSOAs matched by MSOA name (70 of 70)
g = pd.read_csv(R/"gp_lsoa_all.csv"); P = pd.read_csv(O/"study2_practice_table.csv", index_col=0)
g = g[g.PRACTICE_CODE.isin(P.index) & g.LSOA_CODE.isin(L.index)].merge(L[["net_income"]], left_on="LSOA_CODE", right_index=True)
P["net_income"] = g.groupby("PRACTICE_CODE").apply(lambda d: np.average(d.net_income, weights=d.NUMBER_OF_PATIENTS), include_groups=False)
P.round(2).to_csv(O/"study2_practice_table.csv")
B = P[P.den2 >= 30].dropna(subset=["mmr2_booster", "net_income"]).copy()
print("n", len(B), "income range", int(B.net_income.min()), int(B.net_income.max()))
print("spearman net_income vs mmr2", spearmanr(B.net_income, B.mmr2_booster), " vs income_dep", round(spearmanr(B.net_income, B.income_dep)[0], 2))
B["q"] = pd.qcut(B.net_income, 5, labels=["Q1 lowest income", "Q2", "Q3", "Q4", "Q5 highest"])
Q = B.groupby("q", observed=True).apply(lambda d: pd.Series({"practices": len(d), "mean net income": d.net_income.mean(), "MMR2+booster %": np.average(d.mmr2_booster, weights=d.den2)}), include_groups=False); print(Q.round(1).to_string()); Q.round(1).to_csv(O/"study2_netincome_quintiles.csv")
for cols in (["net_income"], ["income_dep"], ["net_income", "income_dep"], ["net_income", "pct_black"], ["net_income", "pct_hh_no_english_adult"]):
    r = sm.WLS(B.mmr2_booster, sm.add_constant(B[cols]), weights=B.den2).fit(); print(cols, "R2", round(r.rsquared, 2), {k: (round(v, 4), round(r.pvalues[k], 3)) for k, v in r.params.items() if k != "const"})
