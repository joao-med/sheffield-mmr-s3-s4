import json, pathlib, sys, numpy as np, pandas as pd, geopandas as gpd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
from statsmodels.stats.proportion import proportion_confint

M = pathlib.Path(sys.argv[1])
R = M / "data" / "raw"
O = M / "results"
OUT = M / "report" / "S3_S4"
OUT.mkdir(exist_ok=True)
DIS = ["S3", "S4"]
COVB = [70, 80, 90, 95]
PALC = ["#a50026", "#f46d43", "#fee08b", "#a6d96a", "#006837"]
COVL = ["under 70", "70 to under 80", "80 to under 90", "90 to under 95", "95 or more"]

L = pd.read_csv(O / "map_lsoa_table.csv").set_index("lsoa")
L2D = json.loads((R / "lsoa_district.json").read_text())
L["dist"] = pd.Series(L2D)
D = pd.read_csv(O / "map_practices.csv", index_col=0)
D["district"] = D.postcode.str.extract(r"^(S\d+)")[0]
f5 = pd.read_csv(R / "fingertips_93926.csv")
f5 = f5[f5["Parent Code"].eq("E38000146") & f5["Time period"].eq("2024/25")].drop_duplicates("Area Code").set_index("Area Code")
f18 = pd.read_csv(R / "fingertips_93925.csv")
f18 = f18[f18["Parent Code"].eq("E38000146") & f18["Time period"].eq("2024/25")].drop_duplicates("Area Code").set_index("Area Code")
D["v5"], D["n5"], D["v18"], D["n18"] = f5.Count, f5.Denominator, f18.Count, f18.Denominator
city5 = D.v5.sum() / D.n5.sum() * 100

# ---------- Figure 1: map of S3 and S4 ----------
gj = json.loads((R / "lsoa21_sheffield_wgs84.geojson").read_text(encoding="utf-8"))
G = gpd.GeoDataFrame.from_features(gj["features"], crs=4326)
G["geometry"] = G.geometry.buffer(0)
P = gpd.GeoDataFrame.from_features(json.loads((R / "districts_sheffield.geojson").read_text())["features"], crs=4326)
P["geometry"] = P.geometry.buffer(0)
sel = P[P.d.isin(DIS)]
x0, y0, x1, y1 = sel.total_bounds
pad = .006
x0, x1, y0, y1 = x0 - pad, x1 + pad, y0 - pad, y1 + pad
G = G.cx[x0:x1, y0:y1]
fig, ax = plt.subplots(figsize=(12, 7.2))
cols = [PALC[min(int(np.digitize(v, COVB)), 4)] if pd.notna(v) else "#ddd" for v in G["cov"]]
G.plot(ax=ax, color=cols, edgecolor="#777", linewidth=.25)
P[~P.d.isin(DIS)].boundary.plot(ax=ax, color="#555", linewidth=1, linestyle="--")
sel.boundary.plot(ax=ax, color="#000", linewidth=2.4)
for _, r in sel.iterrows():
    c = r.geometry.representative_point()
    ax.text(c.x, c.y, r.d, fontsize=26, fontweight="bold", color="#000", alpha=.28, ha="center", va="center")
inside = D[(D.lon.between(x0, x1)) & (D.lat.between(y0, y1))]
ax.scatter(inside.lon, inside.lat, s=inside.n5.fillna(20) / 1.6, facecolors="none", edgecolors="k", linewidths=.9, zorder=5)
foc = D[D.district.isin(DIS)].sort_values("lat", ascending=False)
ys = np.linspace(y1 - .004, y0 + .004, len(foc))
for (_, r), yl in zip(foc.iterrows(), ys):
    ax.annotate(f"{r['name'][:34]} ({r.district})\n{r.v5 / r.n5 * 100:.0f}% of {int(r.n5)} children", (r.lon, r.lat), xytext=(x1 + .004, yl), fontsize=8, va="center", annotation_clip=False,
                arrowprops=dict(arrowstyle="-", color="#7a0000", lw=.7), bbox=dict(boxstyle="round,pad=.2", fc="white", ec="#7a0000", lw=.6))
ax.set_xlim(x0, x1)
ax.set_ylim(y0, y1)
ax.set_aspect(1 / np.cos(np.radians(53.38)))
ax.axis("off")
ax.set_title("Postcode districts S3 and S4: estimated MMR coverage by neighbourhood (two doses + booster at age 5, 2024/25)", fontsize=11)
h = [Patch(fc=c, ec="#555", label=l) for c, l in zip(PALC, COVL)] + [Line2D([], [], marker="o", ls="", mfc="none", mec="k", ms=8, label="GP practice (size = children in cohort)")]
ax.legend(handles=h, loc="lower center", bbox_to_anchor=(.5, -.09), ncol=6, fontsize=8.5, frameon=False, title="% of 5-year-olds (neighbourhood estimate from the practices its residents use); thick outline = S3 and S4", title_fontsize=8.5)
fig.savefig(OUT / "S3_S4_1_map.png", dpi=190, bbox_inches="tight")
plt.close(fig)

# ---------- Figure 2: practices in S3 and S4 ----------
q = D[D.district.isin(DIS)].copy()
q["p5"] = q.v5 / q.n5 * 100
q["p18"] = q.v18 / q.n18 * 100
q = q.sort_values(["district", "p5"], ascending=[True, True]).reset_index()
fig, ax = plt.subplots(figsize=(10.5, 4.6))
for i, r in q.iterrows():
    lo, hi = proportion_confint(r.v5, r.n5, method="wilson")
    ax.errorbar(r.p5, i, xerr=[[r.p5 - lo * 100], [hi * 100 - r.p5]], fmt="o", color="#c0392b" if r.district == "S3" else "#1f4e79", capsize=3)
    ax.scatter(r.p18, i, marker="D", s=26, color="#888", zorder=4)
    ax.text(101.5, i, f"n={int(r.n5)}", va="center", fontsize=8)
ax.axvline(95, color="grey", ls=":", lw=1)
ax.text(95.3, len(q) - .45, "95% target", fontsize=8, color="grey")
ax.axvline(city5, color="#555", ls="--", lw=1)
ax.text(city5 - .3, len(q) - .45, f"Sheffield, all practices {city5:.1f}%", fontsize=8, color="#555", ha="right")
ax.set_yticks(range(len(q)))
ax.set_yticklabels([f"{n} ({d})" for n, d in zip(q["name"], q.district)], fontsize=8.5)
ax.set_xlim(35, 106)
ax.set_xlabel("% of 5-year-olds vaccinated, 2024/25 (circle: two MMR doses + booster, 95% CI; diamond: one dose by 18 months)", fontsize=8.5)
ax.set_title("GP practices located in S3 (red) and S4 (blue)", fontsize=11)
fig.tight_layout()
fig.savefig(OUT / "S3_S4_2_practices.png", dpi=190)
plt.close(fig)

# ---------- shared census aggregation by district ----------
def piv(name):
    d = pd.read_csv(R / f"census_{name}.csv")
    c = [x for x in d.columns if x.startswith("C2021") and x.endswith("NAME")][0]
    return d.pivot_table(index="GEOGRAPHY_CODE", columns=c, values="OBS_VALUE", aggfunc="first")


E, AG, HS, HC, LG = piv("ethnic"), piv("age5"), piv("hhsize"), piv("hhcomp"), piv("language")
BL, AS = "Black, Black British, Black Welsh, Caribbean or African", "Asian, Asian British or Asian Welsh"
ETH = pd.DataFrame({"White British": E["White: English, Welsh, Scottish, Northern Irish or British"],
                    "Other White": E["White: Irish"] + E["White: Gypsy or Irish Traveller"] + E["White: Roma"] + E["White: Other White"],
                    "Pakistani": E[AS + ": Pakistani"], "Bangladeshi": E[AS + ": Bangladeshi"], "Other Asian": E[AS + ": Indian"] + E[AS + ": Chinese"] + E[AS + ": Other Asian"],
                    "Black": E[BL], "Mixed or multiple": E["Mixed or Multiple ethnic groups"], "Arab and other": E["Other ethnic group"]})
ETHC = ["#9aa5b1", "#5d6d7e", "#e67e22", "#f4d03f", "#8e5a3c", "#6c3483", "#2e86c1", "#17a589"]
grp = {d: L.index[L.dist.eq(d)] for d in DIS}
grp["Rest of Sheffield"] = L.index[~L.dist.isin(DIS)]
grp["Sheffield"] = L.index

# ---------- Figure 3: ethnic composition pies ----------
fig, ax = plt.subplots(1, 3, figsize=(13, 4.6))
for a, k in zip(ax, ["S3", "S4", "Rest of Sheffield"]):
    v = ETH.loc[grp[k]].sum()
    a.pie(v, colors=ETHC, startangle=90, counterclock=False, wedgeprops=dict(edgecolor="white"))
    a.set_title(f"{k}\n{int(v.sum()):,} residents, {len(grp[k])} neighbourhoods", fontsize=10)
fig.legend(handles=[Patch(fc=c, label=f"{n}") for n, c in zip(ETH.columns, ETHC)], loc="lower center", ncol=8, fontsize=8.5, frameon=False)
fig.suptitle("Ethnic group of residents (Census 2021), neighbourhoods assigned to each postcode district", fontsize=11)
fig.tight_layout(rect=[0, .07, 1, .94])
fig.savefig(OUT / "S3_S4_3_ethnicity.png", dpi=190)
plt.close(fig)
share = pd.DataFrame({k: ETH.loc[grp[k]].sum() / ETH.loc[grp[k]].sum().sum() * 100 for k in ["S3", "S4", "Rest of Sheffield"]}).round(1)
share.to_csv(OUT / "S3_S4_ethnicity_percent.csv")

# ---------- Figure 4: other characteristics vs rest of Sheffield ----------
def stats(idx):
    pop = L.loc[idx, "pop"]
    hh = LG.loc[idx, "Total: All households"].sum()
    noeng = LG.loc[idx, [c for c in LG.columns if c.startswith("No ")]].sum(axis=1).sum()
    hh5 = HS.loc[idx, ["5 people in household", "6 people in household", "7 people in household", "8 or more people in household"]].sum().sum()
    dk = HC.loc[idx, ["Single family household: Married or civil partnership couple: Dependent children", "Single family household: Cohabiting couple family: With dependent children",
                      "Single family household: Lone parent family: With dependent children", "Other household types: With dependent children"]].sum().sum()
    return {"Income deprivation score x100": float(np.average(L.loc[idx, "income_dep"], weights=pop) * 100), "Black residents (%)": ETH.loc[idx, "Black"].sum() / ETH.loc[idx].sum().sum() * 100,
            "White British residents (%)": ETH.loc[idx, "White British"].sum() / ETH.loc[idx].sum().sum() * 100, "Households with no English-speaking adult (%)": noeng / hh * 100,
            "Households with 5 or more people (%)": hh5 / HS.loc[idx, "Total: All households"].sum() * 100, "Households with dependent children (%)": dk / HC.loc[idx, "Total: All households"].sum() * 100,
            "Residents aged 0 to 4 (%)": AG.loc[idx, "Aged 4 years and under"].sum() / AG.loc[idx, "Total"].sum() * 100}


S = pd.DataFrame({k: stats(grp[k]) for k in ["S3", "S4", "Rest of Sheffield"]}).round(1)
S.to_csv(OUT / "S3_S4_characteristics.csv")
fig, ax = plt.subplots(2, 4, figsize=(14, 6.2))
ax = ax.ravel()
colk = {"S3": "#c0392b", "S4": "#1f4e79", "Rest of Sheffield": "#888"}
for a, (ind, row) in zip(ax, S.iterrows()):
    for i, k in enumerate(["S3", "S4", "Rest of Sheffield"]):
        a.scatter(row[k], 2 - i, s=90, color=colk[k], zorder=3)
        a.text(row[k], 2 - i + .27, f"{row[k]:.1f}", ha="center", fontsize=8.5)
    a.set_yticks([2, 1, 0])
    a.set_yticklabels(["S3", "S4", "Rest of\nSheffield"] if a in (ax[0], ax[4]) else ["", "", ""], fontsize=9)
    a.set_ylim(-.6, 2.8)
    a.set_xlim(0, max(row) * 1.25)
    a.set_title(ind, fontsize=9)
    a.grid(axis="x", alpha=.3)
ax[7].axis("off")
fig.suptitle("S3 and S4 compared with the rest of Sheffield (population-weighted; Census 2021 and IMD 2025)", fontsize=11)
fig.tight_layout(rect=[0, 0, 1, .95])
fig.savefig(OUT / "S3_S4_4_characteristics.png", dpi=190)
plt.close(fig)
print(S.to_string())
print(share.to_string())
print(q[["name", "district", "n5", "p5", "p18"]].round(1).to_string(index=False))
print("LSOAs: S3", len(grp["S3"]), "S4", len(grp["S4"]))
