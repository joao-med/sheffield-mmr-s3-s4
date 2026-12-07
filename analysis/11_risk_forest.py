import pandas as pd, numpy as np, pathlib, sys, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, statsmodels.api as sm
M = pathlib.Path(sys.argv[1]); R = M/"data"/"raw"; O = M/"results"
P = pd.read_csv(O/"study2_practice_table.csv", index_col=0)
EX = [("income_dep", "Income deprivation"), ("pct_black", "% Black residents"), ("pct_hh_no_english_adult", "% households, no English-speaking adult"), ("pct_muslim", "% Muslim residents")]
def counts(i, years):
    f = pd.read_csv(R/f"fingertips_{i}.csv"); f = f[f["Parent Code"].eq("E38000146") & f["Time period"].isin(years)].drop_duplicates(["Area Code", "Time period"])
    g = f.groupby("Area Code").agg(vacc=("Count", "sum"), n=("Denominator", "sum"), yrs=("Time period", "nunique")); g["unvacc"] = g.n - g.vacc; return g
def analyse(G, key):
    out = []; fig, ax = plt.subplots(2, 4, figsize=(15.5, 7.2))
    for j, (v, lab) in enumerate(EX):
        d = G.copy(); d["q"] = pd.qcut(d[v], 5, labels=False) + 1
        X = pd.get_dummies(d.q).astype(float); X.columns = range(1, 6); off = np.log(d.n)
        m = sm.GLM(d.unvacc, X, family=sm.families.Poisson(), offset=off).fit(cov_type="HC1")
        b, se = m.params.values, m.bse.values; risk = np.exp(b)*100; rlo, rhi = np.exp(b-1.96*se)*100, np.exp(b+1.96*se)*100
        Rm = np.zeros((4, 5)); Rm[:, 0] = -1; Rm[range(4), range(1, 5)] = 1; tt = m.t_test(Rm); rr = np.exp(tt.effect); ci = np.exp(tt.conf_int())
        rd = risk[1:]-risk[0]; rdse = np.sqrt((risk[1:]*se[1:])**2 + (risk[0]*se[0])**2)
        Xt = sm.add_constant(d.q.astype(float)); mt = sm.GLM(d.unvacc, Xt, family=sm.families.Poisson(), offset=off).fit(cov_type="HC1"); tr = np.exp(mt.params["q"]); trci = np.exp(mt.conf_int().loc["q"]); trp = mt.pvalues["q"]
        gq = d.groupby("q").agg(children=("n", "sum"), events=("unvacc", "sum"), practices=("n", "size"))
        for q in range(1, 6):
            k = q-2
            out.append((key, lab, q, int(gq.children[q]), int(gq.events[q]), int(gq.practices[q]), round(risk[q-1], 1), round(rlo[q-1], 1), round(rhi[q-1], 1),
                        1.0 if q == 1 else round(rr[k], 2), np.nan if q == 1 else round(ci[k, 0], 2), np.nan if q == 1 else round(ci[k, 1], 2),
                        0.0 if q == 1 else round(rd[k], 1), np.nan if q == 1 else round(rd[k]-1.96*rdse[k], 1), np.nan if q == 1 else round(rd[k]+1.96*rdse[k], 1), round(tr, 2), round(trci[0], 2), round(trci[1], 2), round(trp, 4)))
        a = ax[0, j]; a.errorbar(range(1, 6), risk, yerr=[risk-rlo, rhi-risk], fmt="o", color="#1f4e79", capsize=3); a.set_xticks(range(1, 6)); a.set_ylim(0, max(45, rhi.max()+3))
        a.set_title(lab, fontsize=10); a.set_ylabel("Not vaccinated, % (95% CI)" if j == 0 else ""); a.set_xlabel("Catchment quintile (1 = lowest)", fontsize=8)
        a.text(.03, .96, f"RD Q5 vs Q1: {rd[3]:.1f} pp ({rd[3]-1.96*rdse[3]:.1f} to {rd[3]+1.96*rdse[3]:.1f})", transform=a.transAxes, fontsize=7.5, va="top")
        a2 = ax[1, j]; a2.errorbar(range(2, 6), rr, yerr=[rr-ci[:, 0], ci[:, 1]-rr], fmt="s", color="#9c2b2b", capsize=3); a2.axhline(1, color="grey", lw=1, ls="--")
        a2.set_yscale("log"); a2.set_yticks([.5, 1, 2, 4, 8]); a2.set_yticklabels(["0.5", "1", "2", "4", "8"]); a2.set_ylim(.4, 10); a2.set_xticks(range(1, 6)); a2.set_xlim(.6, 5.4)
        a2.set_ylabel("Relative risk vs Q1 (95% CI, log scale)" if j == 0 else ""); a2.set_xlabel("Catchment quintile", fontsize=8)
        a2.text(.03, .96, f"per quintile step: RR {tr:.2f} ({trci[0]:.2f}-{trci[1]:.2f}), p {'<0.001' if trp < .001 else f'{trp:.3f}'}", transform=a2.transAxes, fontsize=7.5, va="top")
        for q, r_, l_, h_ in zip(range(2, 6), rr, ci[:, 0], ci[:, 1]): a2.text(q, h_*1.12, f"{r_:.1f}\n({l_:.1f}-{h_:.1f})", ha="center", fontsize=6.5)
    return out, fig
cols = ["cohort_set", "exposure", "quintile", "children", "not_vaccinated", "practices", "risk_pct", "risk_lo", "risk_hi", "RR", "RR_lo", "RR_hi", "RD_pp", "RD_lo", "RD_hi", "trend_RR_per_quintile", "trend_lo", "trend_hi", "trend_p"]
allrows = []
sets = {"age5_2024": (93926, ["2024/25"], 30, 1, "Two MMR doses + booster at age 5, 2024/25 cohort"),
        "pooled_18m": (93925, ["2021/22", "2022/23", "2023/24", "2024/25"], 120, 4, "MMR1 by 18 months, four cohorts pooled (2021/22-2024/25)"),
        "pooled_age5": (93926, ["2021/22", "2022/23", "2023/24", "2024/25"], 120, 4, "Two MMR doses + booster at age 5, four cohorts pooled (2021/22-2024/25)")}
for key, (i, yrs, mn, ny, title) in sets.items():
    G = counts(i, yrs).join(P[[v for v, _ in EX]]); G = G[(G.n >= mn) & (G.yrs == ny)].dropna()
    rows, fig = analyse(G, key); allrows += rows
    fig.suptitle(f"{title}: {len(G)} practices, {int(G.n.sum()):,} children, {int(G.unvacc.sum()):,} not fully vaccinated ({G.unvacc.sum()/G.n.sum()*100:.1f}%)", fontsize=10.5)
    fig.tight_layout(rect=[0, 0, 1, .96]); fig.savefig(O/f"risk_forest_{key}.png", dpi=190); plt.close(fig)
T = pd.DataFrame(allrows, columns=cols); T.to_csv(O/"risk_measures_full.csv", index=False)
print(T[T.quintile.isin([1, 5])][["cohort_set", "exposure", "quintile", "children", "not_vaccinated", "risk_pct", "risk_lo", "risk_hi", "RR", "RR_lo", "RR_hi", "RD_pp", "RD_lo", "RD_hi", "trend_RR_per_quintile", "trend_lo", "trend_hi", "trend_p"]].to_string(index=False))
