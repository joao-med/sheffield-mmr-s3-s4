import pandas as pd, numpy as np, pathlib, sys, json, statsmodels.api as sm
M = pathlib.Path(sys.argv[1]); R = M/"data"/"raw"; O = M/"results"; N = {}
# --- LA series anomaly ---
a = pd.read_csv(R/"fingertips_30311.csv"); a = a[a["Area Name"].eq("Sheffield") & a["Category Type"].isna()].drop_duplicates("Time period").set_index("Time period")
b = pd.read_csv(R/"fingertips_30310.csv"); b = b[b["Area Name"].eq("Sheffield") & b["Category Type"].isna()].drop_duplicates("Time period").set_index("Time period")
gap = (b.Value - a.Value); o = gap.drop("2015/16"); N["gap_mean_others"] = round(o.mean(), 2); N["gap_sd_others"] = round(o.std(), 2); N["gap_z_2015"] = round((gap["2015/16"]-o.mean())/o.std(), 1)
a["inc"] = a.Denominator - a.Count; coh = [f"{y}/{str(y+1)[2:]}" for y in range(2013, 2025)]
s = a.loc[coh]; N["coh_n"] = int(s.Denominator.sum()); N["coh_inc"] = int(s.inc.sum()); N["coh_pct"] = round(s.inc.sum()/s.Denominator.sum()*100, 1)
r_nb = (a.loc["2014/15", "inc"]/a.loc["2014/15", "Denominator"] + a.loc["2016/17", "inc"]/a.loc["2016/17", "Denominator"])/2
rep = r_nb*a.loc["2015/16", "Denominator"]; inc2 = s.inc.sum() - a.loc["2015/16", "inc"] + rep
N["coh_inc_repl"] = int(round(inc2)); N["coh_pct_repl"] = round(inc2/s.Denominator.sum()*100, 1)
# --- practice screening 2024/25 ---
P = pd.read_csv(O/"study2_practice_table.csv", index_col=0)
f = pd.read_csv(R/"fingertips_93926.csv"); f = f[f["Parent Code"].eq("E38000146") & f["Time period"].eq("2024/25")].drop_duplicates("Area Code").set_index("Area Code")
N["practices_listed"] = len(f); N["practices_with_exposure"] = int(P.imd.notna().sum()); small = f[f.Denominator < 30]
N["practices_lt30"] = len(small); N["children_lt30"] = int(small.Denominator.sum()); N["children_all"] = int(f.Denominator.sum())
N["den_min"], N["den_median"], N["den_max"] = int(f.Denominator.min()), int(f.Denominator.median()), int(f.Denominator.max())
N["share_sheffield_lsoa_median"] = round(P.share_in_sheffield_lsoas.median(), 1); N["share_sheffield_lsoa_min"] = round(P.share_in_sheffield_lsoas.min(), 1)
g = pd.read_csv(R/"gp_lsoa_all.csv"); N["closed_rows"] = int((g.LSOA_CODE == "CLOSED").sum())
B = P[(P.den2 >= 30)].dropna(subset=["mmr2_booster", "income_dep"]).copy(); N["n_main"] = len(B)
# --- adjusted models with CI + influence ---
B["unvacc"] = np.nan
def wls(cols, d): X = sm.add_constant(d[cols]); return sm.WLS(d.mmr2_booster, X, weights=d.den2).fit()
def cooks(cols, d):  # Cook's distance of the weighted fit = OLS on sqrt(weight)-scaled data
    w = np.sqrt(d.den2.values); X = sm.add_constant(d[cols]).values*w[:, None]; return sm.OLS(d.mmr2_booster.values*w, X).fit().get_influence().cooks_distance[0]
m0 = wls(["income_dep"], B); N["A_coef"] = [round(m0.params["income_dep"], 1), *[round(x, 1) for x in m0.conf_int().loc["income_dep"]]]; N["A_R2"] = round(m0.rsquared, 2)
cd = cooks(["income_dep"], B); out = B.index[cd > 4/len(B)]; N["cooks_flagged_A"] = len(out)
rows = []
for v, lab in [("pct_black", "% Black"), ("pct_black_african", "% Black African"), ("pct_arab", "% Arab"), ("pct_hh_no_english_adult", "% households, no English-speaking adult"), ("pct_pakistani", "% Pakistani"), ("pct_bangladeshi", "% Bangladeshi"), ("pct_roma_traveller", "% Roma or Gypsy/Traveller"), ("pct_muslim", "% Muslim"), ("pct_jewish", "% Jewish"), ("pct_social_rent", "% social renters")]:
    r = wls(["income_dep", v], B); ci = r.conf_int().loc[v]; cdv = cooks(["income_dep", v], B); keep = B.index[cdv <= 4/len(B)]
    r2 = wls(["income_dep", v], B.loc[keep]); ci2 = r2.conf_int().loc[v]
    rows.append((lab, round(r.params[v], 2), round(ci[0], 2), round(ci[1], 2), round(r.pvalues[v], 4), round(r.rsquared, 2), len(keep), round(r2.params[v], 2), round(ci2[0], 2), round(ci2[1], 2), round(r2.pvalues[v], 4)))
T = pd.DataFrame(rows, columns=["variable", "coef", "lo", "hi", "p", "R2", "n_after_cooks", "coef_cooks", "lo_cooks", "hi_cooks", "p_cooks"]); T.to_csv(O/"report_adjusted_models.csv", index=False); print(T.to_string(index=False))
# SII
B = B.sort_values("income_dep", ascending=False); cum = B.den2.cumsum(); B["ridit"] = (cum-B.den2/2)/B.den2.sum()
ms = sm.WLS(B.mmr2_booster, sm.add_constant(B.ridit), weights=B.den2).fit(); N["SII"] = [round(ms.params["ridit"], 1), *[round(x, 1) for x in ms.conf_int().loc["ridit"]]]
# practice outcome range main sample, small-practice instability
N["min_cov_main"], N["max_cov_main"] = round(B.mmr2_booster.min(), 1), round(B.mmr2_booster.max(), 1)
json.dump(N, open(O/"report_numbers.json", "w"), indent=1); print(json.dumps(N, indent=1))
