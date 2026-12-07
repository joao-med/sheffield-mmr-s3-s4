import json, pathlib, sys, numpy as np, pandas as pd, geopandas as gpd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Wedge, Patch
from shapely import affinity

M = pathlib.Path(sys.argv[1])
R = M / "data" / "raw"
O = M / "results"
OUT = M / "report" / "heterogeneity"
OUT.mkdir(exist_ok=True)
L = pd.read_csv(O / "map_lsoa_table.csv").set_index("lsoa")
E = pd.read_csv(R / "census_ethnic.csv").pivot_table(index="GEOGRAPHY_CODE", columns="C2021_ETH_20_NAME", values="OBS_VALUE", aggfunc="first")
BL, AS = "Black, Black British, Black Welsh, Caribbean or African", "Asian, Asian British or Asian Welsh"
ETH = pd.DataFrame({"White British": E["White: English, Welsh, Scottish, Northern Irish or British"], "Other White": E["White: Irish"] + E["White: Gypsy or Irish Traveller"] + E["White: Roma"] + E["White: Other White"],
                    "Pakistani": E[AS + ": Pakistani"], "Bangladeshi": E[AS + ": Bangladeshi"], "Other Asian": E[AS + ": Indian"] + E[AS + ": Chinese"] + E[AS + ": Other Asian"],
                    "Black": E[BL], "Mixed or multiple": E["Mixed or Multiple ethnic groups"], "Arab and other": E["Other ethnic group"]}).loc[L.index]
ETHC = ["#9aa5b1", "#5d6d7e", "#e67e22", "#f4d03f", "#8e5a3c", "#6c3483", "#2e86c1", "#17a589"]
SH = ETH.div(ETH.sum(axis=1), axis=0) * 100
L["wb"] = SH["White British"]
L["inc"] = L.income_dep * 100
q80, q90 = L.inc.quantile(.8), L.inc.quantile(.9)
L["fifth"] = L.inc >= q80
L["tenth"] = L.inc >= q90
print(f"most deprived fifth: score x100 >= {q80:.1f} ({int(L.fifth.sum())} LSOAs); tenth: >= {q90:.1f} ({int(L.tenth.sum())})")
print(f"White British share in the most deprived fifth: min {L.wb[L.fifth].min():.1f}, median {L.wb[L.fifth].median():.1f}, max {L.wb[L.fifth].max():.1f}")
print(f"White British majority (50 percent or more): {int((L.wb[L.fifth] >= 50).sum())} of {int(L.fifth.sum())} in the fifth; {int((L.wb[L.tenth] >= 50).sum())} of {int(L.tenth.sum())} in the tenth")

gj = json.loads((R / "lsoa21_sheffield_wgs84.geojson").read_text(encoding="utf-8"))
G = gpd.GeoDataFrame.from_features(gj["features"], crs=4326)
G["geometry"] = G.geometry.buffer(0)
c0 = np.cos(np.radians(53.38))
G["geometry"] = G.geometry.apply(lambda g: affinity.scale(g, xfact=c0, yfact=1, origin=(0, 0)))  # equal-aspect coordinates, so pies are round
G = G.set_index("code").join(L[["name", "place", "inc", "wb", "fifth", "tenth"]], rsuffix="_t")
pts = G.geometry.representative_point()
tx0, ty0, tx1, ty1 = G[G.fifth].total_bounds
pad = .012
ext = (tx0 - pad, tx1 + pad, ty0 - pad, ty1 + pad)
Gc = G.cx[ext[0]:ext[1], ext[2]:ext[3]]

# ---- 1. pies on the map: the most deprived tenth ----
fig, ax = plt.subplots(figsize=(11, 14))
Gc.plot(ax=ax, color="#eeeeee", edgecolor="#bbb", linewidth=.3)
G[G.tenth].plot(ax=ax, color="#fbe3dd", edgecolor="#a50f15", linewidth=.7)
rad = .0042
for code, r in G[G.tenth].iterrows():
    p = pts[code]
    a0 = 90
    for v, c in zip(SH.loc[code].values, ETHC):
        if v <= 0:
            continue
        ax.add_patch(Wedge((p.x, p.y), rad, a0 - v * 3.6, a0, facecolor=c, edgecolor="white", linewidth=.3, zorder=5))
        a0 -= v * 3.6
ax.set_xlim(ext[0], ext[1])
ax.set_ylim(ext[2], ext[3])
ax.set_aspect("equal")
ax.axis("off")
ax.set_title(f"Same income deprivation, different populations: ethnic composition of the {int(L.tenth.sum())} most income-deprived neighbourhoods (top tenth, score x100 of {q90:.0f} or more)", fontsize=11)
ax.legend(handles=[Patch(fc=c, label=n) for n, c in zip(ETH.columns, ETHC)], loc="lower center", bbox_to_anchor=(.5, -.07), ncol=8, fontsize=8.5, frameon=False)
fig.savefig(OUT / "heterogeneity_1_pies_on_map.png", dpi=190, bbox_inches="tight")
plt.close(fig)

# ---- 2. % White British map with the most deprived fifth outlined ----
fig, ax = plt.subplots(figsize=(12.5, 9))
Gc.plot(ax=ax, column="wb", cmap="PuOr", vmin=0, vmax=100, edgecolor="#777", linewidth=.2, legend=True, legend_kwds={"shrink": .55, "label": "% White British residents", "location": "left", "pad": .02})
G[G.fifth].boundary.plot(ax=ax, color="#000", linewidth=1.5)
top = G[G.fifth].sort_values("wb")
lab = pd.concat([top.head(3), top.tail(3)])
xs = ext[1] - .002
ys = np.linspace(ext[3] - .004, ext[2] + .01, len(lab))
for (code, r), yl in zip(lab.sort_values("wb", ascending=False).iterrows(), ys):
    p = pts[code]
    ax.annotate(f"{r.place}\n{r.wb:.0f}% White British", (p.x, p.y), xytext=(ext[1] + .004, yl), fontsize=8, va="center", annotation_clip=False, arrowprops=dict(arrowstyle="-", lw=.7), bbox=dict(boxstyle="round,pad=.2", fc="white", ec="#555", lw=.5))
ax.set_xlim(ext[0], ext[1])
ax.set_ylim(ext[2], ext[3])
ax.set_aspect("equal")
ax.axis("off")
ax.set_title(f"White British share by neighbourhood; black outline = most income-deprived fifth of Sheffield (score x100 of {q80:.0f} or more)", fontsize=11)
fig.savefig(OUT / "heterogeneity_2_white_british_map.png", dpi=190, bbox_inches="tight")
plt.close(fig)

# ---- 3. scatter: deprivation versus White British share ----
fig, ax = plt.subplots(figsize=(10, 6.2))
ax.scatter(L.inc[~L.fifth], L.wb[~L.fifth], s=16, color="#bbb", label="Other neighbourhoods")
ax.scatter(L.inc[L.fifth], L.wb[L.fifth], s=30, color="#a50f15", label=f"Most income-deprived fifth ({int(L.fifth.sum())} neighbourhoods)")
ax.axvspan(q80, L.inc.max() + 2, color="#a50f15", alpha=.06)
for code, off in [(top.index[0], (-95, 14)), (top.index[1], (8, -16)), (top.index[-1], (-120, 10)), (top.index[-2], (8, 12))]:
    r = L.loc[code]
    ax.annotate(f"{r.place} ({r['name'][-4:]}): {r.wb:.0f}%", (r.inc, r.wb), xytext=off, textcoords="offset points", fontsize=8, arrowprops=dict(arrowstyle="-", lw=.5))
ax.set_xlabel("Income deprivation score x100 (IMD 2025)")
ax.set_ylabel("White British residents (%)")
ax.set_title("Neighbourhoods with similarly high income deprivation differ widely in their population", fontsize=11)
ax.legend(frameon=False, loc="upper right")
ax.grid(alpha=.25)
fig.tight_layout()
fig.savefig(OUT / "heterogeneity_3_scatter.png", dpi=190)
plt.close(fig)

# table
T = pd.concat([L.loc[L.tenth, ["place", "name", "inc"]].round(1), SH[L.tenth].round(1)], axis=1).sort_values("White British", ascending=False)
T.to_csv(OUT / "most_deprived_tenth_ethnic_percent.csv")
print(T.head(5).to_string())
print(T.tail(5).to_string())
