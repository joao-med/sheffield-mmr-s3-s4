import requests, pandas as pd, geopandas as gpd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, pathlib, sys, json
M = pathlib.Path(sys.argv[1]); R = M/"data"/"raw"; O = M/"results"
L = pd.read_csv(O/"study2_lsoa_table.csv")
U = "https://services-eu1.arcgis.com/LofPdYS1FbUP0Hf1/arcgis/rest/services/Lower_layer_Super_Output_Areas_December_2021_Boundaries_EW_BGC_V5__7203918579177758597/FeatureServer/0/query"
codes = ",".join(f"'{c}'" for c in L.lsoa)
r = requests.post(U, data={"where": f"LSOA21CD IN ({codes})", "outFields": "LSOA21CD", "outSR": 27700, "f": "geojson"}, timeout=180)
(R/"lsoa21_sheffield.geojson").write_text(r.text)
g = gpd.GeoDataFrame.from_features(json.loads((R/"lsoa21_sheffield.geojson").read_text())["features"]); print(len(g))
g = g.merge(L, left_on="LSOA21CD", right_on="lsoa")
fig, ax = plt.subplots(1, 3, figsize=(16, 5.6))
for a, (v, t, c) in zip(ax, [("income_dep", "Income deprivation score (IMD 2025)", "Reds"), ("pct_black", "% Black residents (Census 2021)", "Purples"), ("pct_hh_no_english_adult", "% households with no English-speaking adult", "Blues")]):
    g.plot(column=v, cmap=c, ax=a, legend=True, linewidth=.1, edgecolor="grey", legend_kwds={"shrink": .6}); a.set_title(t, fontsize=10); a.axis("off")
plt.tight_layout(); plt.savefig(O/"study2_lsoa_maps.png", dpi=200)
