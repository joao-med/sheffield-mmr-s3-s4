import pandas as pd, numpy as np, pathlib, sys, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from statsmodels.stats.proportion import proportion_confint

M = pathlib.Path(sys.argv[1])
O = M / "results"
FG = M / "report" / "figures"
a = pd.read_csv(O / "allchildren_la_cohorts.csv", index_col=0)
a["pct"] = a.incomplete / a.Denominator * 100
fig, ax = plt.subplots(1, 2, figsize=(13, 4.6), gridspec_kw={"width_ratios": [2.3, 1]})
x = np.arange(len(a))
i0, i1 = list(a.index).index("2013/14"), list(a.index).index("2024/25")
ax[0].axvspan(i0 - .5, i1 + .5, color="#eef3fa")
ax[0].plot(x, a.pct, "o-", color="#c0392b")
ax[0].set_ylabel("% without two MMR doses by age 5")
ax[0].set_ylim(0, 18)
ax[0].set_xticks(x)
ax[0].set_xticklabels(a.index, rotation=60, fontsize=8)
ax[0].set_title("Sheffield, cohort by cohort (local authority)", fontsize=10)
ax[0].annotate("2015/16: after the\n2013 campaign",(list(a.index).index("2015/16"), a.pct["2015/16"]), xytext=(6.6, 5.3), fontsize=8, arrowprops=dict(arrowstyle="-", lw=.6))
tot = a.loc["2013/14":"2024/25"]
ax[0].text(i0, 16.8, f"Shaded: 12 cohorts, {int(tot.Denominator.sum()):,} children,\n{int(tot.incomplete.sum()):,} ({tot.incomplete.sum() / tot.Denominator.sum() * 100:.1f}%) without two doses", fontsize=8.5, va="top")
rows = [("One dose by 18 months", 2662, 22928), ("Two doses + booster\nat age 5", 4107, 25613)]
for k, (lab, e, n) in enumerate(rows):
    p = e / n * 100
    lo, hi = proportion_confint(e, n, method="wilson")
    ax[1].errorbar(p, 1 - k, xerr=[[p - lo * 100], [hi * 100 - p]], fmt="o", color="#1f4e79", capsize=4)
    ax[1].text(p, 1 - k + .17, f"{p:.1f}% ({e:,} of {n:,})", ha="center", fontsize=8.5)
ax[1].set_yticks([1, 0])
ax[1].set_yticklabels([r[0] for r in rows], fontsize=9)
ax[1].set_ylim(-.6, 1.6)
ax[1].set_xlim(8, 20)
ax[1].set_xlabel("% not fully vaccinated (95% CI)")
ax[1].set_title("67 practices, four cohorts pooled", fontsize=10)
fig.tight_layout()
fig.savefig(FG / "cohorts_other_ages.png", dpi=190)
print(tot.Denominator.sum(), tot.incomplete.sum())
