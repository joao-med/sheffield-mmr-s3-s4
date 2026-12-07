import pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, pathlib, sys
M = pathlib.Path(sys.argv[1]); R = M/"data"/"raw"; O = M/"results"
def la(i, name):
    d = pd.read_csv(R/f"fingertips_{i}.csv"); d = d[d["Area Name"].eq(name) & d["Category Type"].isna()]
    return d.drop_duplicates("Time period").set_index("Time period")["Value"]
rows = {}
for lab, i in [("MMR1 age 2", 30309), ("MMR1 age 5", 30310), ("MMR2 age 5", 30311)]:
    rows[f"Sheffield {lab}"] = la(i, "Sheffield"); rows[f"England {lab}"] = la(i, "England")
t = pd.DataFrame(rows); t["Sheffield dose gap (MMR1 age5 - MMR2 age5)"] = t["Sheffield MMR1 age 5"] - t["Sheffield MMR2 age 5"]
t["England dose gap"] = t["England MMR1 age 5"] - t["England MMR2 age 5"]
t.round(1).to_csv(O/"study1_la_timeseries.csv"); print(t.round(1).to_string())
fig, ax = plt.subplots(1, 2, figsize=(13, 4.6))
for lab, c in [("MMR1 age 5", "#1f77b4"), ("MMR2 age 5", "#d62728")]:
    ax[0].plot(t.index, t[f"Sheffield {lab}"], color=c, marker="o", label=f"Sheffield {lab}")
    ax[0].plot(t.index, t[f"England {lab}"], color=c, ls="--", alpha=.6, label=f"England {lab}")
ax[0].axhline(95, color="gray", lw=.8); ax[0].text(0, 95.2, "95% target", fontsize=8)
ax[0].set_ylabel("% of children aged 5"); ax[0].set_title("MMR coverage at age 5"); ax[0].legend(fontsize=7)
ax[1].plot(t.index, t["Sheffield dose gap (MMR1 age5 - MMR2 age5)"], color="k", marker="o", label="Sheffield")
ax[1].plot(t.index, t["England dose gap"], color="k", ls="--", alpha=.6, label="England")
ax[1].set_title("Gap between first and second dose (percentage points)"); ax[1].legend()
for a in ax: a.tick_params(axis="x", rotation=60)
plt.tight_layout(); plt.savefig(O/"study1_timeseries.png", dpi=200)
# practice level, Sheffield (ICB 03N)
p = {}
for i in (93925, 93926):
    d = pd.read_csv(R/f"fingertips_{i}.csv"); d = d[d["Parent Code"].eq("E38000146") | d["Parent Name"].astype(str).str.contains("03N")]
    p[i] = d
for i, d in p.items():
    g = d.groupby("Time period")["Value"].agg(n="count", median="median", min="min", max="max", below90=lambda v: (v < 90).sum(), below85=lambda v: (v < 85).sum())
    print(i, "\n", g.round(1).to_string()); g.round(1).to_csv(O/f"study1_practice_{i}.csv")
