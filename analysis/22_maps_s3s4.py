import json, pathlib, sys, numpy as np, pandas as pd, geopandas as gpd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Wedge, Patch
from shapely import affinity

M = pathlib.Path(sys.argv[1])
R = M / "data" / "raw"
O = M / "results"
OUT = M / "report" / "S3_S4_maps"
OUT.mkdir(exist_ok=True)
L = pd.read_csv(O / "map_lsoa_table.csv").set_index("lsoa")
gj = json.loads((R / "lsoa21_sheffield_wgs84.geojson").read_text(encoding="utf-8"))
L["fifth"] = (L.income_dep * 100) >= (L.income_dep * 100).quantile(.8)
E = pd.read_csv(R / "census_ethnic.csv").pivot_table(index="GEOGRAPHY_CODE", columns="C2021_ETH_20_NAME", values="OBS_VALUE", aggfunc="first")
BL, AS = "Black, Black British, Black Welsh, Caribbean or African", "Asian, Asian British or Asian Welsh"
ETH = pd.DataFrame({"White British": E["White: English, Welsh, Scottish, Northern Irish or British"], "Other White": E["White: Irish"] + E["White: Gypsy or Irish Traveller"] + E["White: Roma"] + E["White: Other White"],
                    "Pakistani": E[AS + ": Pakistani"], "Bangladeshi": E[AS + ": Bangladeshi"], "Other Asian": E[AS + ": Indian"] + E[AS + ": Chinese"] + E[AS + ": Other Asian"],
                    "Black": E[BL], "Mixed or multiple": E["Mixed or Multiple ethnic groups"], "Arab and other": E["Other ethnic group"]}).loc[L.index]
SH = ETH.div(ETH.sum(axis=1), axis=0) * 100
ETHC = ["#9aa5b1", "#5d6d7e", "#e67e22", "#f4d03f", "#8e5a3c", "#6c3483", "#2e86c1", "#17a589"]
COVB, PALC = [70, 80, 90, 95], ["#a50026", "#f46d43", "#fee08b", "#a6d96a", "#006837"]
COVL = ["under 70", "70 to under 80", "80 to under 90", "90 to under 95", "95 or more"]
cl = lambda v: PALC[min(int(np.digitize(v, COVB)), 4)]
c0 = np.cos(np.radians(53.38))
G = gpd.GeoDataFrame.from_features(gj["features"], crs=4326)
G["geometry"] = G.geometry.buffer(0).apply(lambda g: affinity.scale(g, xfact=c0, yfact=1, origin=(0, 0)))  # equal-aspect coordinates, so pies are round
G = G.set_index("code").join(L[["name", "fifth"]])
G["pt"] = G.geometry.representative_point()


from matplotlib.patches import ConnectionPatch


def callouts(fig, ax, items):
    """Labels in figure-fraction columns left and right of the map, each joined to its neighbourhood by a line, so nothing overlaps."""
    items = sorted(items, key=lambda t: t[0].x)
    half = len(items) // 2
    for grp, xc, ha in [(items[:half], .015, "left"), (items[half:], .985, "right")]:
        grp = sorted(grp, key=lambda t: -t[0].y)
        ys = np.linspace(.86, .17, len(grp))
        for (p, txt, ec), yl in zip(grp, ys):
            ax.annotate(txt, (p.x, p.y), xycoords="data", xytext=(xc, yl), textcoords="figure fraction", fontsize=9, ha=ha, va="center", annotation_clip=False, zorder=9,
                        bbox=dict(boxstyle="round,pad=.25", fc="white", ec=ec, lw=1.4), arrowprops=dict(arrowstyle="-", lw=.6, color="#444", shrinkA=0))


# ================= Map 1: S3 and S4, coverage in each neighbourhood =================
S = G[G.dist.isin(["S3", "S4"])].copy()
x0, y0, x1, y1 = S.total_bounds
pad = .004
ext = (x0 - pad, x1 + pad, y0 - pad, y1 + pad)
fig = plt.figure(figsize=(14, 8.4))
ax = fig.add_axes([.22, .11, .56, .76])
ctx = G.cx[ext[0]:ext[1], ext[2]:ext[3]]
ctx.plot(ax=ax, color="#eeeeee", edgecolor="#cccccc", linewidth=.3)
S.plot(ax=ax, color=[cl(v) for v in S["cov"]], edgecolor="white", linewidth=.9, zorder=3)
S[S.fifth].boundary.plot(ax=ax, color="#000", linewidth=1.3, zorder=4)
ax.set_xlim(ext[0], ext[1])
ax.set_ylim(ext[2], ext[3])
ax.set_aspect("equal")
ax.axis("off")
items = [(r.pt, f"{r.place[:26]} ({r['name'][-4:]}, {r.dist}): {r['cov']:.0f}%", cl(r["cov"])) for _, r in S.iterrows()]
callouts(fig, ax, items)
fig.suptitle("MMR coverage in each neighbourhood of postcode districts S3 and S4 (two doses + booster at age 5, 2024/25)", fontsize=12.5, y=.97)
fig.text(.5, .925, "Estimated from the practices where residents are registered. Label colour = coverage class.", ha="center", fontsize=9, color="#555")
h = [Patch(fc=c, ec="#555", label=l) for c, l in zip(PALC, COVL)] + [Patch(fc="none", ec="#000", lw=2.2, label="most income-deprived fifth of Sheffield"), Patch(fc="#eee", ec="#ccc", label="other neighbourhoods")]
fig.legend(handles=h, loc="lower center", ncol=4, fontsize=9, frameon=False, bbox_to_anchor=(.5, .0), title="% of 5-year-olds vaccinated", title_fontsize=9)
fig.savefig(OUT / "map_1_S3_S4_coverage_by_neighbourhood.png", dpi=200)
plt.close(fig)

# ================= Map 2: population of a few neighbourhoods, over income deprivation =================
SEL = ["E01033269", "E01007875", "E01007869", "E01033262", "E01034844", "E01007855"]  # all inside S3 or S4: three with few White British residents, three with the highest White British shares there
T = G.loc[SEL]
bx0, by0, bx1, by1 = T.total_bounds
pad = .008
ext = (x0 - pad, x1 + pad, y0 - pad, y1 + pad)
fig = plt.figure(figsize=(14, 9.6))
ax = fig.add_axes([.26, .2, .48, .68])
S.plot(ax=ax, column="inc", cmap="Reds", vmin=0, vmax=85, edgecolor="white", linewidth=.8, zorder=3)
T.boundary.plot(ax=ax, color="#000", linewidth=2.4, zorder=5)
ax.set_xlim(ext[0], ext[1])
ax.set_ylim(ext[2], ext[3])
ax.set_aspect("equal")
ax.axis("off")
sm = plt.cm.ScalarMappable(cmap="Reds", norm=plt.Normalize(0, 85))
cax = fig.add_axes([.38, .145, .24, .018])
fig.colorbar(sm, cax=cax, orientation="horizontal").set_label("Income deprivation score x100 (IMD 2025), background", fontsize=9)
few, major = SEL[:3], SEL[3:]
for grp, xl, side in [(sorted(few, key=lambda c: -T.loc[c, "pt"].y), .03, "L"), (sorted(major, key=lambda c: -T.loc[c, "pt"].y), .75, "R")]:
    for i, code in enumerate(grp):
        r = T.loc[code]
        pax = fig.add_axes([xl, .66 - i * .27, .22, .22])
        pax.pie(SH.loc[code], colors=ETHC, startangle=90, counterclock=False, wedgeprops=dict(edgecolor="white", linewidth=.8))
        pax.set_title(f"{r.place}\n{r.dist}: {r['cov']:.0f}% vaccinated | White British {SH.loc[code, 'White British']:.0f}%", fontsize=9, y=-.2)
        fig.add_artist(ConnectionPatch(xyA=(1.0 if side == "L" else -1.0, 0), coordsA=pax.transData, xyB=(r.pt.x, r.pt.y), coordsB=ax.transData, arrowstyle="-", color="#000", lw=.9))
fig.text(.13, .93, "Few White British (10% to 23%)", ha="center", fontsize=11.5, fontweight="bold")
fig.text(.87, .93, "Highest White British share (42% to 54%)", ha="center", fontsize=11.5, fontweight="bold")
fig.suptitle("S3 and S4: different populations, none near the 95% target (ethnic group, Census 2021; background = income deprivation of S3 and S4 neighbourhoods)", fontsize=12, y=.985)
fig.legend(handles=[Patch(fc=c, label=n) for n, c in zip(ETH.columns, ETHC)], loc="lower center", ncol=8, fontsize=9, frameon=False, bbox_to_anchor=(.5, .0))
fig.savefig(OUT / "map_2_population_of_selected_neighbourhoods.png", dpi=200)
plt.close(fig)
print("done")
