import pandas as pd, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, pathlib, sys
M = pathlib.Path(sys.argv[1]); O = M/"results"
P = pd.read_csv(O/"study2_practice_table.csv"); P = P[P.den2 >= 30].dropna(subset=["mmr2_booster", "income_dep"])
fig, ax = plt.subplots(1, 3, figsize=(15, 4.6), sharey=True)
for a, (v, lab) in zip(ax, [("income_dep", "Income deprivation score (IMD 2025, catchment-weighted)"), ("pct_black", "% Black residents in catchment"), ("pct_minority", "% non-White-British residents in catchment")]):
    a.scatter(P[v], P.mmr2_booster, s=P.den2/2, alpha=.55, color="#1f6fb4", edgecolor="w")
    z = np.polyfit(P[v], P.mmr2_booster, 1, w=np.sqrt(P.den2)); xs = np.linspace(P[v].min(), P[v].max(), 50); a.plot(xs, np.polyval(z, xs), color="#d62728")
    a.axhline(95, color="gray", lw=.8, ls=":"); a.set_xlabel(lab, fontsize=8)
ax[0].set_ylabel("% age 5 with 2 MMR doses + pre-school booster, 2024/25"); plt.suptitle("Sheffield GP practices (n=%d with at least 30 children); bubble size = children in cohort" % len(P), fontsize=10)
plt.tight_layout(); plt.savefig(O/"study2_scatter.png", dpi=200)
Q = pd.read_csv(O/"study2_income_quintiles.csv"); fig, a = plt.subplots(figsize=(6.5, 4))
a.bar(Q.q, Q["MMR2+booster %"], color="#1f6fb4"); a.axhline(95, color="gray", ls=":"); a.set_ylim(60, 100)
for i, v in enumerate(Q["MMR2+booster %"]): a.text(i, v+.5, f"{v:.0f}%", ha="center")
a.set_ylabel("% 2 MMR doses + booster, age 5"); a.set_title("By quintile of practice-catchment income deprivation", fontsize=9); a.tick_params(axis="x", labelsize=7)
plt.tight_layout(); plt.savefig(O/"study2_quintiles.png", dpi=200)
