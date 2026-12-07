# Income deprivation only, from risk_measures_full.csv (no re-estimation)
import pandas as pd, pathlib, sys, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
M = pathlib.Path(sys.argv[1]); O = M/"results"; FG = M/"report"/"figures"
T = pd.read_csv(O/"risk_measures_full.csv"); T = T[T.exposure == "Income deprivation"]
TITLE = {"age5_2024": "Two MMR doses + booster at age 5, 2024/25 cohort", "pooled_18m": "One MMR dose by 18 months, four cohorts pooled (2021/22-2024/25)",
         "pooled_age5": "Two MMR doses + booster at age 5, four cohorts pooled (2021/22-2024/25)"}
for k, t in TITLE.items():
    d = T[T.cohort_set == k].set_index("quintile"); q = d.index
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.8))
    ax[0].errorbar(q, d.risk_pct, yerr=[d.risk_pct-d.risk_lo, d.risk_hi-d.risk_pct], fmt="o", color="#1f4e79", capsize=3)
    ax[0].set_ylim(0, 45); ax[0].set_ylabel("Not vaccinated, % (95% CI)"); ax[0].text(.03, .96, f"RD Q5 vs Q1: {d.RD_pp[5]:.1f} pp ({d.RD_lo[5]:.1f} to {d.RD_hi[5]:.1f})", transform=ax[0].transAxes, fontsize=8, va="top")
    e = d.iloc[1:]; ax[1].errorbar(e.index, e.RR, yerr=[e.RR-e.RR_lo, e.RR_hi-e.RR], fmt="s", color="#9c2b2b", capsize=3); ax[1].axhline(1, color="grey", ls="--", lw=1)
    ax[1].set_yscale("log"); ax[1].set_yticks([.5, 1, 2, 4, 8]); ax[1].set_yticklabels(["0.5", "1", "2", "4", "8"]); ax[1].set_ylim(.4, 10); ax[1].set_xlim(.6, 5.4)
    ax[1].set_ylabel("Relative risk vs Q1 (95% CI, log scale)")
    for x, r in e.iterrows(): ax[1].text(x, r.RR_hi*1.12, f"{r.RR:.1f}\n({r.RR_lo:.1f}-{r.RR_hi:.1f})", ha="center", fontsize=7)
    ax[1].text(.03, .96, f"per quintile step: RR {d.trend_RR_per_quintile.iloc[0]:.2f} ({d.trend_lo.iloc[0]:.2f}-{d.trend_hi.iloc[0]:.2f}), p <0.001", transform=ax[1].transAxes, fontsize=8, va="top")
    for a in ax: a.set_xticks(range(1, 6)); a.set_xlabel("Income deprivation quintile of practice catchment (1 = least deprived)", fontsize=8)
    fig.suptitle(f"{t}\n{int(d.practices.sum())} practices, {int(d.children.sum()):,} children", fontsize=9.5)
    fig.tight_layout(); fig.savefig(FG/f"s3s4_income_{k}.png", dpi=170); plt.close(fig)
