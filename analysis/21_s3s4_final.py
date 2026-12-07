import json, pathlib, sys, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

M = pathlib.Path(sys.argv[1])
R = M / "data" / "raw"
O = M / "results"
OUT = M / "report" / "S3_S4_final"
OUT.mkdir(exist_ok=True)
L = pd.read_csv(O / "map_lsoa_table.csv").set_index("lsoa")
L["dist"] = pd.Series(json.loads((R / "lsoa_district.json").read_text()))
L["cov"] = pd.Series({f["properties"]["code"]: f["properties"]["cov"] for f in json.loads((R / "lsoa21_sheffield_wgs84.geojson").read_text(encoding="utf-8"))["features"]})
L["inc"] = L.income_dep * 100
E = pd.read_csv(R / "census_ethnic.csv").pivot_table(index="GEOGRAPHY_CODE", columns="C2021_ETH_20_NAME", values="OBS_VALUE", aggfunc="first")
BL, AS = "Black, Black British, Black Welsh, Caribbean or African", "Asian, Asian British or Asian Welsh"
ETH = pd.DataFrame({"White British": E["White: English, Welsh, Scottish, Northern Irish or British"], "Other White": E["White: Irish"] + E["White: Gypsy or Irish Traveller"] + E["White: Roma"] + E["White: Other White"],
                    "Pakistani": E[AS + ": Pakistani"], "Bangladeshi": E[AS + ": Bangladeshi"], "Other Asian": E[AS + ": Indian"] + E[AS + ": Chinese"] + E[AS + ": Other Asian"],
                    "Black": E[BL], "Mixed or multiple": E["Mixed or Multiple ethnic groups"], "Arab and other": E["Other ethnic group"]}).loc[L.index]
SH = ETH.div(ETH.sum(axis=1), axis=0) * 100
ETHC = ["#9aa5b1", "#5d6d7e", "#e67e22", "#f4d03f", "#8e5a3c", "#6c3483", "#2e86c1", "#17a589"]
COVB, PALC = [70, 80, 90, 95], ["#a50026", "#f46d43", "#fee08b", "#a6d96a", "#006837"]
cl = lambda v: PALC[min(int(np.digitize(v, COVB)), 4)]

# ---------- Figure A: coverage in the neighbourhoods of S3 and S4 ----------
s = L[L.dist.isin(["S3", "S4"])].copy()
fig, axs = plt.subplots(2, 1, figsize=(9.5, 6.6), sharex=True, gridspec_kw={"height_ratios": [(s.dist == "S3").sum(), (s.dist == "S4").sum()], "hspace": .12})
for ax, d in zip(axs, ["S3", "S4"]):
    t = s[s.dist == d].sort_values("cov", ascending=False)
    for i, (code, r) in enumerate(t.iterrows()):
        ax.hlines(i, 60, r["cov"], color="#ddd", lw=1.2, zorder=1)
        ax.scatter(r["cov"], i, s=95, color=cl(r["cov"]), edgecolor="k", linewidth=.7, zorder=3)
        ax.text(r["cov"] + 1, i, f"{r['cov']:.0f}%", va="center", fontsize=8.5)
        ax.text(102, i, f"{r.inc:.0f}", va="center", ha="center", fontsize=9, color="#a50f15" if r.inc >= 49 else "#555")
    ax.set_yticks(range(len(t)))
    ax.set_yticklabels([f"{r.place} ({r['name'][-4:]})" for _, r in t.iterrows()], fontsize=8.5)
    ax.set_ylim(len(t) - .4, -.6)
    ax.axvline(95, color="grey", ls=":", lw=1)
    ax.set_xlim(60, 104)
    ax.set_ylabel(d, rotation=0, fontsize=16, fontweight="bold", labelpad=22, va="center")
    ax.tick_params(axis="y", length=0)
    for sp in ["top", "right", "left"]:
        ax.spines[sp].set_visible(False)
axs[0].text(95.3, -.55, "95% target", fontsize=8, color="grey")
axs[0].text(102, -1.35, "Income\ndeprivation", ha="center", va="bottom", fontsize=8, color="#444")
axs[1].set_xlabel("Estimated % of 5-year-olds with two MMR doses + booster, 2024/25")
fig.suptitle("Vaccination coverage in each neighbourhood of postcode districts S3 and S4", fontsize=12, y=.97)
fig.text(.01, .005, "Neighbourhood = LSOA. Coverage is estimated from the practices where residents are registered. Income deprivation is the IMD 2025 score x100; red = most deprived fifth of Sheffield (49 or more).", fontsize=7.5, color="#555")
fig.savefig(OUT / "S3_S4_coverage_by_neighbourhood.png", dpi=200, bbox_inches="tight")
plt.close(fig)

# ---------- Figure B: population of a few neighbourhoods ----------
rows = [("Few White British residents", ["E01033269", "E01007869", "E01007875"]), ("White British majority", ["E01007946", "E01007848", "E01007943"])]
fig, axs = plt.subplots(2, 3, figsize=(11, 8.2))
for ri, (lab, codes) in enumerate(rows):
    for ci, code in enumerate(codes):
        ax = axs[ri, ci]
        v = SH.loc[code]
        ax.pie(v, colors=ETHC, startangle=90, counterclock=False, wedgeprops=dict(edgecolor="white", linewidth=1))
        r = L.loc[code]
        ax.set_title(f"{r.place} ({r['name'][-4:]}), {r.dist}\ncoverage {r['cov']:.0f}%  |  income deprivation {r.inc:.0f}\nWhite British residents: {v['White British']:.0f}%", fontsize=9.5, color="#a50026" if r["cov"] < 70 else "#222")
    axs[ri, 0].text(-1.55, 0, lab, rotation=90, ha="center", va="center", fontsize=11, fontweight="bold")
fig.legend(handles=[Patch(fc=c, label=n) for n, c in zip(ETH.columns, ETHC)], loc="lower center", ncol=8, fontsize=8.5, frameon=False)
fig.suptitle("Different populations, similar problem: ethnic composition of neighbourhoods with high income deprivation and low coverage", fontsize=11.5, y=.97)
fig.tight_layout(rect=[0, .05, 1, .94])
fig.savefig(OUT / "population_of_selected_neighbourhoods.png", dpi=200, bbox_inches="tight")
plt.close(fig)
print(s[["dist", "place", "name", "inc", "cov"]].sort_values(["dist", "cov"]).round(1).to_string())
print(L.loc[sum([c for _, c in rows], []), ["dist", "place", "name", "inc", "cov"]].assign(wb=SH["White British"]).round(1).to_string())
