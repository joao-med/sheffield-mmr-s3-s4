import pandas as pd, numpy as np, pathlib, sys, statsmodels.api as sm, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
M = pathlib.Path(sys.argv[1]); R = M/"data"/"raw"; O = M/"results"; FG = M/"report"/"figures"
P = pd.read_csv(O/"study2_practice_table.csv", index_col=0)
EX = [("pct_white_british", "White British residents"), ("pct_black", "Black residents"), ("pct_black_african", "Black African residents"), ("pct_arab", "Arab residents"),
      ("pct_pakistani", "Pakistani residents"), ("pct_bangladeshi", "Bangladeshi residents"), ("pct_roma_traveller", "Roma or Gypsy/Traveller residents"),
      ("pct_muslim", "Muslim residents"), ("pct_jewish", "Jewish residents"), ("pct_hh_no_english_adult", "Households with no English-speaking adult")]
def counts(i, years, mn, ny):
    f = pd.read_csv(R/f"fingertips_{i}.csv"); f = f[f["Parent Code"].eq("E38000146") & f["Time period"].isin(years)].drop_duplicates(["Area Code", "Time period"])
    g = f.groupby("Area Code").agg(vacc=("Count", "sum"), n=("Denominator", "sum"), yrs=("Time period", "nunique")); g["unvacc"] = g.n - g.vacc
    return g[(g.n >= mn) & (g.yrs == ny)].join(P[["income_dep"] + [v for v, _ in EX]]).dropna()
SETS = {"Two doses + booster at age 5, 2024/25 cohort": (93926, ["2024/25"], 30, 1), "One dose by 18 months, four cohorts pooled": (93925, ["2021/22", "2022/23", "2023/24", "2024/25"], 120, 4),
        "Two doses + booster at age 5, four cohorts pooled": (93926, ["2021/22", "2022/23", "2023/24", "2024/25"], 120, 4)}
def fit(d, extra_cols):
    X = sm.add_constant(d[extra_cols].astype(float)); return sm.GLM(d.unvacc, X, family=sm.families.Poisson(), offset=np.log(d.n)).fit(cov_type="HC1")
rows = []
for name, (i, yrs, mn, ny) in SETS.items():
    G = counts(i, yrs, mn, ny); n_pr = len(G)
    # income deprivation: highest vs lowest fifth, no further adjustment
    d = G.copy(); d["q"] = pd.qcut(d.income_dep, 5, labels=False)+1; Z = pd.get_dummies(d.q, prefix="q", drop_first=True)
    m = fit(pd.concat([d, Z], axis=1), list(Z.columns)); ci = np.exp(m.conf_int().loc["q_5"]); rows.append((name, n_pr, "Income deprivation (not adjusted)", np.exp(m.params["q_5"]), ci[0], ci[1], m.pvalues["q_5"]))
    for v, lab in EX:
        d = G.copy()
        try: d["q"] = pd.qcut(d[v], 5, labels=False)+1
        except ValueError: d["q"] = pd.qcut(d[v].rank(method="first"), 5, labels=False)+1
        Z = pd.get_dummies(d.q, prefix="q", drop_first=True); m = fit(pd.concat([d, Z], axis=1), ["income_dep"] + list(Z.columns)); ci = np.exp(m.conf_int().loc["q_5"])
        rows.append((name, n_pr, lab, np.exp(m.params["q_5"]), ci[0], ci[1], m.pvalues["q_5"]))
T = pd.DataFrame(rows, columns=["outcome", "practices", "characteristic", "RR", "lo", "hi", "p"]); T.to_csv(O/"adjusted_rr.csv", index=False)
print(T.round(2).to_string(index=False))
# forest figure, three panels
fig, ax = plt.subplots(1, 3, figsize=(15, 4.9), sharey=True); labs = list(dict.fromkeys(T.characteristic))[::-1]
for a, (name, g) in zip(ax, T.groupby("outcome", sort=False)):
    g = g.set_index("characteristic").loc[labs]
    for y, (c, r) in enumerate(g.iterrows()):
        col = "#444" if "not adjusted" in c else ("#c0392b" if r.lo > 1 else ("#2e7d32" if r.hi < 1 else "#888"))
        a.errorbar(r.RR, y, xerr=[[r.RR-r.lo], [r.hi-r.RR]], fmt="o", color=col, capsize=3)
        a.text(max(r.hi*1.08, 1), y, f"{r.RR:.2f} ({r.lo:.2f}-{r.hi:.2f})", va="center", fontsize=7.5)
    a.axvline(1, color="grey", ls="--", lw=1); a.set_xscale("log"); a.set_xticks([.25, .5, 1, 2, 4, 8]); a.set_xticklabels(["0.25", "0.5", "1", "2", "4", "8"]); a.set_xlim(.2, 40)
    a.set_yticks(range(len(labs))); a.set_yticklabels(labs, fontsize=8.5); a.set_title(f"{name}\n({g.practices.iloc[0]} practices)", fontsize=9.5); a.set_xlabel("Relative risk of not being fully vaccinated (95% CI, log scale)", fontsize=8)
fig.suptitle("Highest versus lowest fifth of practices for each characteristic, adjusted for income deprivation", fontsize=10.5); fig.tight_layout(rect=[0, 0, 1, .95]); fig.savefig(FG/"adjusted_rr.png", dpi=190)
