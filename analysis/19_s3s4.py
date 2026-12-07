# Read-only summary for S3/S4: general (vs Sheffield) and specific (practices, LSOAs). Writes only s3s4_* files.
import json, pathlib, sys, numpy as np, pandas as pd, geopandas as gpd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
M = pathlib.Path(sys.argv[1]); R = M/"data"/"raw"; O = M/"results"; FG = M/"report"/"figures"
D = pd.read_csv(O/"map_practices.csv", index_col=0); D["district"] = D.postcode.str.extract(r"^(S\d+)")[0]
L = pd.read_csv(O/"map_lsoa_table.csv").set_index("lsoa")
def hh(f, col, codes):
    d = pd.read_csv(R/f, dtype={col+"_CODE": str}).pivot_table(index="GEOGRAPHY_CODE", columns=col+"_CODE", values="OBS_VALUE", aggfunc="first")
    return 100 * d[codes].sum(axis=1) / d["0"]
L["pct_hh_5plus"] = hh("census_hhsize.csv", "C2021_HHSIZE_10", ["_5", "_6", "_7", "_8"])
L["pct_hh_dep_children"] = hh("census_hhcomp.csv", "C2021_HHCOMP_15", ["_5", "_8", "_10", "_13"])
L["district"] = pd.Series(json.load(open(R/"lsoa_district.json")))
S = pd.read_csv(O/"district_summary.csv")
g = pd.read_csv(R/"gp_lsoa_all.csv"); g = g[g.LSOA_CODE.isin(L.index) & g.PRACTICE_CODE.isin(D.index)]
ok = D[D.n >= 30]
def est(col):
    w = g[g.PRACTICE_CODE.isin(ok.index)].copy(); w["v"] = w.PRACTICE_CODE.map(ok[col])
    return w.groupby("LSOA_CODE").apply(lambda d: np.average(d.v, weights=d.NUMBER_OF_PATIENTS), include_groups=False)
L["cov5"], L["cov18"] = est("cov"), est("cov18")
T = L.district.isin(["S3", "S4"])
BAD, OK, GREY = "#c0392b", "#2c7fb8", "#bbbbbb"
city = S.not_fully_vaccinated.sum() / S.children.sum()
cityc = 100 * (1 - city)

# 1 general: coverage by district
fig, ax = plt.subplots(figsize=(9, 4.2)); s = S.sort_values("cov_2doses_booster_pct")
ax.bar(s.district, s.cov_2doses_booster_pct, color=[BAD if d in ("S3", "S4") else GREY for d in s.district])
ax.axhline(cityc, color="k", ls="--", lw=1); ax.text(0, cityc + 1, f"Sheffield {cityc:.0f}%", fontsize=9)
ax.axhline(95, color=OK, ls=":", lw=1); ax.text(0, 96, "95% target", fontsize=9, color=OK)
ax.set_ylabel("2 MMR doses + booster at age 5 (%)"); ax.set_title("Coverage by postcode district, 2024/25"); ax.set_ylim(50, 100)
plt.tight_layout(); plt.savefig(FG/"s3s4_districts.png", dpi=150); plt.close()

# 2 general: S3+S4 vs rest (population-weighted LSOA profile)
def prof(d):
    w = d["pop"]; f = lambda c: np.average(d[c], weights=w)
    return pd.Series({"income deprivation": f("income_dep"), "% White British": f("pct_white_british"), "% Pakistani": f("pct_pakistani"), "% Bangladeshi": f("pct_bangladeshi"),
                      "% Black": f("pct_black"), "% Roma/Traveller": f("pct_roma_traveller"), "% Other White": f("pct_other_white"), "% Arab": f("pct_arab"),
                      "% no English-speaking adult (hh)": f("pct_hh_no_english_adult"), "% social rent": f("pct_social_rent"),
                      "% households with 5+ people": f("pct_hh_5plus"), "% households with dependent children": f("pct_hh_dep_children")})
P = pd.DataFrame({"S3": prof(L[L.district == "S3"]), "S4": prof(L[L.district == "S4"]), "Sheffield": prof(L)}).round(2)
P.loc["income deprivation"] = P.loc["income deprivation"].round(3)
P.to_csv(O/"s3s4_profile.csv")
eth = ["% White British", "% Pakistani", "% Bangladeshi", "% Black", "% Roma/Traveller", "% Other White", "% Arab"]
E = P.loc[eth].T; E["Other / not listed"] = 100 - E.sum(axis=1)
cols = ["#999999", "#2c7fb8", "#41b6c4", "#d95f0e", "#8856a7", "#f2c14e", "#7fbf7b", "#dddddd"]
ax = E.plot.barh(stacked=True, figsize=(9, 3.2), color=cols, width=.7); ax.set_xlabel("% of residents (Census 2021)")
ax.set_title("Ethnic composition: S3, S4, Sheffield"); ax.legend(bbox_to_anchor=(1, 1), fontsize=8, frameon=False); ax.invert_yaxis()
plt.tight_layout(); plt.savefig(FG/"s3s4_ethnic_mix.png", dpi=150); plt.close()

hc = P.loc[["% households with 5+ people", "% households with dependent children", "% social rent"]].T
ax = hc.T.plot.bar(figsize=(8, 3.6), color=[BAD, "#e6a23c", GREY], width=.75, rot=0); ax.set_ylabel("% of households (Census 2021)")
ax.set_title("Household context: crowding proxy and dependent children"); ax.legend(frameon=False, fontsize=8)
plt.tight_layout(); plt.savefig(FG/"s3s4_households.png", dpi=150); plt.close()

# 3 specific: practices, dose gap and gap to Sheffield
X = D[D.district.isin(["S3", "S4"])].sort_values("cov")
fig, ax = plt.subplots(figsize=(9, 4)); y = np.arange(len(X))
ax.hlines(y, X["cov"], X.cov18, color=GREY, lw=3); ax.scatter(X.cov18, y, c=OK, s=60, label="1 dose by 18 months", zorder=3)
ax.scatter(X["cov"], y, c=BAD, s=60, label="2 doses + booster at 5y", zorder=3)
ax.axvline(cityc, color="k", ls="--", lw=1); ax.axvline(95, color=OK, ls=":", lw=1)
ax.set_yticks(y); ax.set_yticklabels([f"{r['name']} ({r.postcode.split()[0]}, n={int(r.n)})" for _, r in X.iterrows()], fontsize=8)
ax.set_xlabel("Coverage (%)"); ax.set_title("S3/S4 practices, 2024/25"); ax.legend(fontsize=8, loc="upper left")
plt.tight_layout(); plt.savefig(FG/"s3s4_practices.png", dpi=150); plt.close()
X2 = X.assign(gap_dose=(X.cov18 - X["cov"]).round(1), gap_vs_city=(X["cov"] - cityc).round(1))
X2[["name", "postcode", "n", "cov18", "cov", "gap_dose", "gap_vs_city", "income_dep", "pct_black", "pct_hh_no_english_adult"]].to_csv(O/"s3s4_practices.csv")

# 4 specific: LSOAs inside S3/S4, estimated coverage vs minority share and deprivation
Z = L[T].dropna(subset=["cov5"])
fig, ax = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
for a, (c, lab) in zip(ax, [("pct_minority", "% minority ethnic (LSOA)"), ("income_dep", "income deprivation score")]):
    sc = a.scatter(Z[c], Z.cov5, c=Z.pct_hh_no_english_adult if c == "pct_minority" else Z.pct_minority, s=Z["pop"] / 30, cmap="viridis", edgecolor="k", lw=.3)
    a.set_xlabel(lab); a.axhline(cityc, color="k", ls="--", lw=1)
    plt.colorbar(sc, ax=a, label="% hh no English adult" if c == "pct_minority" else "% minority")
ax[0].set_ylabel("Estimated coverage at 5y (%)"); fig.suptitle("S3/S4 neighbourhoods (bubble = population); estimates come from practices, not from children", fontsize=10)
plt.tight_layout(); plt.savefig(FG/"s3s4_lsoa_scatter.png", dpi=150); plt.close()

# 5 maps: S3/S4 LSOAs, coverage and minority share
gj = gpd.GeoDataFrame.from_features(json.load(open(R/"lsoa21_sheffield_wgs84.geojson"))["features"], crs=4326); gj["geometry"] = gj.geometry.buffer(0); key = "code"
G = gj[["code", "geometry"]].merge(L[["district", "cov5", "pct_minority", "income_dep"]], left_on=key, right_index=True); Gt = G[G.district.isin(["S3", "S4"])]
fig, ax = plt.subplots(1, 3, figsize=(13, 4.5))
for a, (c, t, cm) in zip(ax, [("cov5", "Estimated coverage at 5y (%)", "RdYlBu"), ("pct_minority", "% minority ethnic", "Purples"), ("income_dep", "Income deprivation", "Oranges")]):
    G.plot(ax=a, color="#eeeeee", lw=0); Gt.plot(column=c, ax=a, cmap=cm, legend=True, edgecolor="w", lw=.3, legend_kwds={"shrink": .6})
    G[G.district.isin(["S3", "S4"])].dissolve("district").boundary.plot(ax=a, color="k", lw=1)
    xmin, ymin, xmax, ymax = Gt.total_bounds; a.set_xlim(xmin - .005, xmax + .005); a.set_ylim(ymin - .003, ymax + .003); a.set_axis_off(); a.set_title(t, fontsize=10)
plt.tight_layout(); plt.savefig(FG/"s3s4_maps.png", dpi=150); plt.close()

# numbers
a = S[S.district.isin(["S3", "S4"])]; r = S[~S.district.isin(["S3", "S4"])]
num = {"city_cov": round(cityc, 1), "S3S4_children": int(a.children.sum()), "S3S4_not_full": int(a.not_fully_vaccinated.sum()),
       "S3S4_cov": round(100 * (1 - a.not_fully_vaccinated.sum() / a.children.sum()), 1), "rest_cov": round(100 * (1 - r.not_fully_vaccinated.sum() / r.children.sum()), 1),
       "share_children": round(100 * a.children.sum() / S.children.sum(), 1), "share_not_full": round(100 * a.not_fully_vaccinated.sum() / S.not_fully_vaccinated.sum(), 1),
       "n_lsoa": int(T.sum()), "corr_cov_minority": round(Z.cov5.corr(Z.pct_minority), 2), "corr_cov_income": round(Z.cov5.corr(Z.income_dep), 2), "corr_cov_noeng": round(Z.cov5.corr(Z.pct_hh_no_english_adult), 2), "corr_cov_5plus": round(Z.cov5.corr(Z.pct_hh_5plus), 2), "corr_cov_depchild": round(Z.cov5.corr(Z.pct_hh_dep_children), 2)}
json.dump(num, open(O/"s3s4_numbers.json", "w"), indent=1); print(json.dumps(num, indent=1)); print(P.to_string()); print(X2[["name", "n", "cov18", "cov", "gap_dose", "gap_vs_city"]].to_string())
