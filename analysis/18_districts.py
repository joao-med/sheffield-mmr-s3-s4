import json, pathlib, sys, os, re, numpy as np, pandas as pd, geopandas as gpd

M = pathlib.Path(sys.argv[1])
R = M / "data" / "raw"
O = M / "results"
D = pd.read_csv(O / "map_practices.csv", index_col=0)  # all 74 Sheffield practices, no size filter
D["district"] = D.postcode.str.extract(r"^(S\d+)")
f5 = pd.read_csv(R / "fingertips_93926.csv")
f5 = f5[f5["Parent Code"].eq("E38000146") & f5["Time period"].eq("2024/25")].drop_duplicates("Area Code").set_index("Area Code")
f18 = pd.read_csv(R / "fingertips_93925.csv")
f18 = f18[f18["Parent Code"].eq("E38000146") & f18["Time period"].eq("2024/25")].drop_duplicates("Area Code").set_index("Area Code")
D["vacc5"], D["n5"] = f5.Count, f5.Denominator
D["vacc18"], D["n18"] = f18.Count, f18.Denominator
rows = []
for dist, g in D.groupby("district"):
    rows.append({"district": dist, "practices": len(g), "small_practices_lt30": int((g.n5 < 30).sum()), "children": int(g.n5.sum()), "not_fully_vaccinated": int((g.n5 - g.vacc5).sum()),
                 "cov_2doses_booster_pct": round(g.vacc5.sum() / g.n5.sum() * 100, 1), "cov_1dose_18m_pct": round(g.vacc18.sum() / g.n18.sum() * 100, 1),
                 "lowest_practice": g.sort_values("cov").iloc[0]["name"] + f" ({g['cov'].min():.0f}%)", "practice_list": "; ".join(f"{r['name']} ({r['cov']:.0f}%, n={int(r.n5)})" for _, r in g.sort_values("cov").iterrows())})
S = pd.DataFrame(rows)
S["sort"] = S.district.str[1:].astype(int)
S = S.sort_values("sort").drop(columns="sort")
S.to_csv(O / "district_summary.csv", index=False)
print(S[["district", "practices", "small_practices_lt30", "children", "cov_2doses_booster_pct", "cov_1dose_18m_pct"]].to_string(index=False))
print("totals:", int(S.practices.sum()), "practices,", int(S.children.sum()), "children")
# district polygons (missinglink/uk-postcode-polygons); keep districts that have a practice or hold Sheffield LSOAs
poly = json.load(open(pathlib.Path(os.environ["TEMP"]) / "S.geojson"))
P = gpd.GeoDataFrame.from_features(poly["features"], crs=4326)
P["geometry"] = P.geometry.buffer(0)
lso = json.load(open(R / "lsoa21_sheffield_wgs84.geojson"))
G = gpd.GeoDataFrame.from_features(lso["features"], crs=4326)
G["geometry"] = G.geometry.buffer(0)
pts = G.copy()
pts["geometry"] = G.geometry.representative_point()
j = gpd.sjoin(pts, P[["name", "geometry"]], how="left", predicate="within")
code2d = dict(zip(j.code, j["name"]))
n_l = j.groupby("name").size()
keep = set(S.district) | set(n_l[n_l >= 3].index)
P = P[P["name"].isin(keep)].copy()
st = S.set_index("district")
feats = []
for _, r in P.iterrows():
    s = st.loc[r["name"]] if r["name"] in st.index else None
    props = {"d": r["name"], "prac": int(s.practices) if s is not None else 0, "kids": int(s.children) if s is not None else 0, "nfv": int(s.not_fully_vaccinated) if s is not None else 0,
             "cov": float(s.cov_2doses_booster_pct) if s is not None else None, "cov18": float(s.cov_1dose_18m_pct) if s is not None else None,
             "low": s.lowest_practice if s is not None else "", "list": s.practice_list if s is not None else "", "nl": int(n_l.get(r["name"], 0))}
    feats.append({"type": "Feature", "properties": props, "geometry": json.loads(gpd.GeoSeries([r.geometry]).to_json())["features"][0]["geometry"]})
(R / "districts_sheffield.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": feats}), encoding="utf-8")
(R / "lsoa_district.json").write_text(json.dumps(code2d), encoding="utf-8")
print("districts kept:", sorted(keep, key=lambda x: int(x[1:])))
print("LSOAs without a district:", sum(1 for v in code2d.values() if not isinstance(v, str)))
