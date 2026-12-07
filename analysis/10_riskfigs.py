import pandas as pd, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, pathlib, sys
M = pathlib.Path(sys.argv[1]); O = M/"results"
T = pd.read_csv(O/"study2_risk_measures.csv"); T = T[T.quintile != "excess"].copy(); T["quintile"] = T.quintile.astype(int)
ex = ["Income deprivation", "% Black", "% households no English adult", "% Muslim"]
fig, ax = plt.subplots(1, 4, figsize=(15, 4), sharey=True)
for a, e in zip(ax, ex):
    d = T[T.exposure == e].sort_values("quintile"); b = a.bar(d.quintile, d["risk_unvaccinated_%"], color=["#9ecae1"]*4 + ["#d62728"])
    for q, r, rr in zip(d.quintile, d["risk_unvaccinated_%"], d.RR_vs_Q1): a.text(q, r+.6, f"{r:.0f}%" + ("" if q == 1 else f"\nRR {rr:.1f}"), ha="center", fontsize=8)
    a.set_title(e, fontsize=10); a.set_xlabel("Quintile of practice catchment (1 = lowest)", fontsize=8); a.set_ylim(0, 40)
ax[0].set_ylabel("% of 5-year-olds without 2 MMR + booster")
plt.suptitle("Risk of an incomplete schedule at age 5, Sheffield practices, 2024/25 (66 practices, 6,162 children)", fontsize=10); plt.tight_layout(); plt.savefig(O/"risk_quintiles_2024.png", dpi=200); plt.close()
A = pd.read_csv(O/"allchildren_risk_measures.csv"); A = A[A.quintile != "excess"]; A["quintile"] = A.quintile.astype(int)
fig, ax = plt.subplots(1, 2, figsize=(13, 4), sharex=True)
for a, o, t in zip(ax, A.outcome.unique(), ["MMR1 by 18 months", "2 MMR doses + booster at age 5"]):
    d = A[A.outcome == o]
    for i, e in enumerate(ex[::-1]):
        x = d[d.exposure == e]; q1 = x[x.quintile == 1].iloc[0]; q5 = x[x.quintile == 5].iloc[0]
        a.plot([q1["risk_%"], q5["risk_%"]], [i, i], color="grey", lw=2); a.scatter(q1["risk_%"], i, color="#9ecae1", s=70, zorder=3); a.scatter(q5["risk_%"], i, color="#d62728", s=70, zorder=3)
        a.text(q5["risk_%"]+.8, i, f"RR {q5.RR:.1f} ({q5.lo:.1f}-{q5.hi:.1f})", va="center", fontsize=8)
    a.set_yticks(range(4)); a.set_yticklabels(ex[::-1], fontsize=8); a.set_title(t, fontsize=10); a.set_xlim(0, 40); a.set_xlabel("% of children not vaccinated (blue = quintile 1, red = quintile 5)", fontsize=8)
plt.suptitle("Four cohorts pooled, 2021/22 to 2024/25 (67 practices): lowest versus highest catchment quintile", fontsize=10); plt.tight_layout(); plt.savefig(O/"risk_allcohorts.png", dpi=200)
