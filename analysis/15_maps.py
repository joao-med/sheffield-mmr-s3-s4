import json, pathlib, sys, numpy as np, pandas as pd, geopandas as gpd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
M = pathlib.Path(sys.argv[1]); R = M/"data"/"raw"; O = M/"results"; FG = M/"report"/"figures"
gj = json.loads((R/"lsoa21_sheffield_wgs84.geojson").read_text(encoding="utf-8"))
D = pd.read_csv(O/"map_practices.csv", index_col=0); L = pd.read_csv(O/"map_lsoa_table.csv").set_index("lsoa")
g = pd.read_csv(R/"gp_lsoa_all.csv"); g = g[g.LSOA_CODE.isin(L.index) & g.PRACTICE_CODE.isin(D.index)]
ok = D[(D.n >= 30)]


def est(col):
    # LSOA estimate = mean coverage of the practices its residents are registered with,
    # weighted by patients (practices with >= 30 children only)
    w = g[g.PRACTICE_CODE.isin(ok.index)].copy()
    w["v"] = w.PRACTICE_CODE.map(ok[col])
    return w.groupby("LSOA_CODE").apply(lambda d: np.average(d.v, weights=d.NUMBER_OF_PATIENTS), include_groups=False)


cov5, cov18 = est("cov"), est("cov18")
E = pd.read_csv(R/"census_ethnic.csv")
E = E.pivot_table(index="GEOGRAPHY_CODE", columns="C2021_ETH_20_NAME", values="OBS_VALUE", aggfunc="first")
BL = "Black, Black British, Black Welsh, Caribbean or African"
AS = "Asian, Asian British or Asian Welsh"
ETHV = pd.DataFrame({"wb": E["White: English, Welsh, Scottish, Northern Irish or British"],
                     "ow": E["White: Irish"] + E["White: Gypsy or Irish Traveller"] + E["White: Roma"] + E["White: Other White"],
                     "pk": E[AS + ": Pakistani"], "bd": E[AS + ": Bangladeshi"], "oa": E[AS + ": Indian"] + E[AS + ": Chinese"] + E[AS + ": Other Asian"],
                     "bk": E[BL], "mx": E["Mixed or Multiple ethnic groups"], "ar": E["Other ethnic group"]})
assert (ETHV.sum(axis=1) == E["Total: All usual residents"]).all(), "ethnic groups do not add up to the total"
def piv(name):
    d = pd.read_csv(R/f"census_{name}.csv")
    col = [c for c in d.columns if c.startswith("C2021") and c.endswith("NAME")][0]
    return d.pivot_table(index="GEOGRAPHY_CODE", columns=col, values="OBS_VALUE", aggfunc="first")


AG, HS, HC = piv("age5"), piv("hhsize"), piv("hhcomp")
K04 = AG["Aged 4 years and under"] / AG["Total"] * 100
HH5 = (HS["5 people in household"] + HS["6 people in household"] + HS["7 people in household"] + HS["8 or more people in household"]) / HS["Total: All households"] * 100
DEPK = (HC["Single family household: Married or civil partnership couple: Dependent children"] + HC["Single family household: Cohabiting couple family: With dependent children"]
        + HC["Single family household: Lone parent family: With dependent children"] + HC["Other household types: With dependent children"]) / HC["Total: All households"] * 100
L2D = json.loads((R/"lsoa_district.json").read_text(encoding="utf-8"))
for f in gj["features"]:
    c = f["properties"]["code"]
    f["properties"]["cov"] = round(float(cov5.get(c, np.nan)), 1)
    f["properties"]["cov18"] = round(float(cov18.get(c, np.nan)), 1)
    f["properties"]["dist"] = L2D.get(c, "")
    f["properties"]["eth"] = [int(x) for x in ETHV.loc[c].values]
    f["properties"]["k04"] = round(float(K04[c]), 1)
    f["properties"]["hh5"] = round(float(HH5[c]), 1)
    f["properties"]["dk"] = round(float(DEPK[c]), 1)
(R/"lsoa21_sheffield_wgs84.geojson").write_text(json.dumps(gj), encoding="utf-8")
G = gpd.GeoDataFrame.from_features(gj["features"], crs=4326)
G["msoa"] = G.lsoa.str[:-1]
G["geometry"] = G.geometry.buffer(0)  # simplification can leave slivers; repair before dissolving
print("LSOAs with coverage estimate:", int(G["cov"].notna().sum()), "of", len(G), "| range", G["cov"].min(), G["cov"].max())
ms = G.dissolve(by="msoa", aggfunc={"place": "first", "cov": "mean", "inc": "mean", "black": "mean", "noeng": "mean"})
ms["pt"] = ms.geometry.representative_point()
ms[["place", "cov", "inc", "black", "noeng"]].round(1).to_csv(O/"map_msoa_means.csv")
MET = {"cov": ("Two MMR doses + booster at age 5, 2024/25 (%)", "RdYlGn", "% of 5-year-olds (estimate from practices serving each LSOA)", True),
       "inc": ("Income deprivation score x100 (IMD 2025 income domain)", "Reds", "income deprivation score x100", False),
       "black": ("Black residents (% of residents, Census 2021)", "Purples", "% Black residents", False),
       "noeng": ("Households with no English-speaking adult (%, Census 2021)", "Blues", "% households", False)}


def static_cov_colors(v):
    return [PALC[min(int(np.digitize(x, COVB[1:-1])), 4)] for x in v]


PALC = ["#a50026", "#f46d43", "#fee08b", "#a6d96a", "#006837"]
COVB = [0, 70, 80, 90, 95, 100]
COVL = ["under 70", "70 to under 80", "80 to under 90", "90 to under 95", "95 or more (target met)"]


def static(k):
    t, cm, lab, low_bad = MET[k]
    fig, ax = plt.subplots(figsize=(13, 6.2) if k == "cov" else (10.5, 6.2))
    if k == "cov":
        from matplotlib.patches import Patch
        G.plot(ax=ax, color=static_cov_colors(G["cov"]), linewidth=.15, edgecolor="#777")
        h1 = [Patch(fc=c, ec="#555", label=l) for c, l in zip(PALC, COVL)]
        from matplotlib.lines import Line2D
        h1.append(Line2D([], [], marker="o", ls="", mfc="none", mec="k", ms=8, label="GP practice (size = children in cohort)"))
        ax.legend(handles=h1, title="% of 5-year-olds with two MMR doses + booster (estimate from practices serving each LSOA); fixed classes, 95% is the target", loc="upper center", ncol=6, fontsize=8.5, title_fontsize=8.5, frameon=False, bbox_to_anchor=(.5, -.01))
    else:
        G.plot(column=k, cmap=cm, ax=ax, linewidth=.15, edgecolor="#777", legend=True, legend_kwds={"shrink": .6, "label": lab}, missing_kwds={"color": "#ddd"})
    ax.set_aspect(1/np.cos(np.radians(53.4)))
    ax.axis("off")
    ax.set_title(t, fontsize=12)
    X0, X1, Y0, Y1 = -1.60, -1.30, 53.32, 53.47   # urban core of the city, where the gradient is
    ax.set_xlim(X0 - (.12 if k == "cov" else 0), X1 + .13)
    ax.set_ylim(Y0, Y1)

    def column(items, xcol, color, fs):  # labels stacked in a column, joined to their points, so none overlap
        items = sorted(items, key=lambda t: -t[2])
        ys = np.linspace(Y1 - .012, Y0 + .02, len(items))
        for (txt, x, y), yl in zip(items, ys):
            ax.annotate(txt, (x, y), xytext=(xcol, yl), fontsize=7.8, color=color, va="center", arrowprops=dict(arrowstyle="-", color=color, lw=.6),
                        bbox=dict(boxstyle="round,pad=.2", fc="white", ec=color, lw=.5))
    top = ms.sort_values(k, ascending=low_bad).head(8)
    column([(f"{r.place} ({r[k]:.0f}{'' if k == 'inc' else '%'})", r.pt.x, r.pt.y) for _, r in top.iterrows()], X1 + .005, "k", 7.8)
    if k == "cov":
        ok2 = D[D.n >= 30]
        ax.scatter(ok2.lon, ok2.lat, s=ok2.n/3, c="none", edgecolors="k", linewidths=.7, label="GP practice (size = children in cohort)")
        low = ok2.sort_values("cov").head(5)
        for _, r in low.iterrows():
            ax.annotate(f"{r['name'][:30]}\n{r['cov']:.0f}% ({int(r.n)} children)", (r.lon, r.lat), xytext=(X0 - .115, 53.44 - .028*list(low.index).index(_)), fontsize=7.2, color="#7a0000", va="center",
                        arrowprops=dict(arrowstyle="-", color="#7a0000", lw=.6), bbox=dict(boxstyle="round,pad=.2", fc="white", ec="#7a0000", lw=.5))
        pass
    ax.text(0.0, -0.14 if k == "cov" else -0.04, "Right: the 8 neighbourhoods (MSOA) with the " + ("lowest" if low_bad else "highest") + " mean value. " + ("Left, red: the 5 practices with the lowest coverage. " if k == "cov" else "") + "Map shows the urban core; the interactive map covers the whole city.", fontsize=7.5, transform=ax.transAxes)
    fig.tight_layout()
    fig.savefig(FG/f"map_{k}.png", dpi=190, bbox_inches="tight")
    plt.close(fig)


for k in MET:
    static(k)


def brk(k):
    v = G[k].dropna().values
    return [float(np.round(x, 1)) for x in np.quantile(v, [0, .2, .4, .6, .8, 1])]


COVB = [0, 70, 80, 90, 95, 100]  # fixed classes; 95% is the herd-immunity target, so >=95 is the top class
COVL = ["under 70", "70 to under 80", "80 to under 90", "90 to under 95", "95 or more (target met)"]
PAL = {"cov": ["#a50026", "#f46d43", "#fee08b", "#a6d96a", "#006837"], "inc": ["#fee5d9", "#fcae91", "#fb6a4a", "#de2d26", "#a50f15"],
       "black": ["#f2f0f7", "#cbc9e2", "#9e9ac8", "#756bb1", "#54278f"], "noeng": ["#eff3ff", "#bdd7e7", "#6baed6", "#3182bd", "#08519c"]}
cfg = {k: {"title": MET[k][0], "breaks": brk(k), "pal": PAL[k]} for k in MET}
EXTRA = {"k04": ("Residents aged 0 to 4 (% of residents, Census 2021)", ["#fff5eb", "#fdd0a2", "#fdae6b", "#f16913", "#a63603"]),
         "hh5": ("Households with 5 or more people (%, Census 2021)", ["#f6f1e7", "#e6d3a3", "#d4a959", "#b97b2b", "#7a4a12"]),
         "dk": ("Households with dependent children (%, Census 2021)", ["#f0f9e8", "#bae4bc", "#7bccc4", "#43a2ca", "#0868ac"])}
for k, (ttl, pal) in EXTRA.items():
    cfg[k] = {"title": ttl, "breaks": brk(k), "pal": pal}
cfg["cov"]["breaks"] = COVB
cfg["cov"]["labels"] = COVL
cfg["dist"] = {"title": "Postcode district (S1, S2, ...): two MMR doses + booster, practices pooled (%)", "breaks": COVB, "pal": cfg["cov"]["pal"], "labels": COVL}
prac = [{"c": c, "n": r["name"], "pc": r.postcode, "lat": r.lat, "lon": r.lon, "cov": None if pd.isna(r["cov"]) else r["cov"], "cov18": None if pd.isna(r.cov18) else r.cov18,
         "den": None if pd.isna(r.n) else int(r.n), "inc": r.income_dep, "black": r.pct_black, "noeng": r.pct_hh_no_english_adult} for c, r in D.iterrows()]
labels = [{"p": r.place, "lat": r.pt.y, "lon": r.pt.x} for _, r in ms.iterrows()]
html = (M/"analysis"/"map_template.html").read_text(encoding="utf-8").replace("__GEO__", json.dumps(gj)).replace("__CFG__", json.dumps(cfg)).replace("__PRAC__", json.dumps(prac)).replace("__LAB__", json.dumps(labels)).replace("__DIST__", (R/"districts_sheffield.geojson").read_text(encoding="utf-8"))
(M/"report"/"Sheffield_MMR_interactive_map.html").write_text(html, encoding="utf-8")
print("html bytes", len(html))
