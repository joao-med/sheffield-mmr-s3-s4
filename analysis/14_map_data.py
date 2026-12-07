import requests, pandas as pd, numpy as np, json, pathlib, sys, time
M = pathlib.Path(sys.argv[1]); R = M/"data"/"raw"; O = M/"results"; H = {"User-Agent": "Mozilla/5.0"}
L = pd.read_csv(O/"study2_lsoa_table.csv"); P = pd.read_csv(O/"study2_practice_table.csv", index_col=0)
# --- MSOA names, checked against the income file codes ---
nm = pd.read_csv(pathlib.Path(sys.argv[2])/"msoa_names.csv"); nm = nm[nm.Laname.eq("Sheffield")].set_index("msoa11nm")
inc = pd.read_excel(R/"ons_income_fye2023.xlsx", sheet_name="Net annual income", header=3).iloc[:, :2]; inc.columns = ["code", "name"]; inc = inc.set_index("name")
ok = all(inc.loc[n, "code"] == nm.loc[n, "msoa11cd"] for n in nm.index); print("MSOA codes agree between name file and income file:", ok, len(nm))
L["msoa"] = L["name"].str[:-1]; L["place"] = L.msoa.map(nm.msoa11hclnm); print("LSOAs without place name:", int(L.place.isna().sum()))
# --- LSOA polygons in WGS84 ---
U = "https://services-eu1.arcgis.com/LofPdYS1FbUP0Hf1/arcgis/rest/services/Lower_layer_Super_Output_Areas_December_2021_Boundaries_EW_BGC_V5__7203918579177758597/FeatureServer/0/query"
codes = ",".join(f"'{c}'" for c in L.lsoa)
r = requests.post(U, data={"where": f"LSOA21CD IN ({codes})", "outFields": "LSOA21CD", "outSR": 4326, "maxAllowableOffset": 0.0002, "geometryPrecision": 5, "f": "geojson"}, headers=H, timeout=180)
gj = r.json(); print("polygons", len(gj["features"]))
LI = L.set_index("lsoa")
for f in gj["features"]:
    c = f["properties"]["LSOA21CD"]; row = LI.loc[c]
    f["properties"] = {"code": c, "lsoa": row["name"], "place": row.place, "imd": round(row.imd, 1), "inc": round(row.income_dep*100, 1), "black": round(row.pct_black, 1), "noeng": round(row.pct_hh_no_english_adult, 1),
                       "muslim": round(row.pct_muslim, 1), "minority": round(row.pct_minority, 1), "pop": int(row["pop"])}
(R/"lsoa21_sheffield_wgs84.geojson").write_text(json.dumps(gj), encoding="utf-8")
# --- practice locations ---
def ods(c):
    for i in range(3):
        try:
            j = requests.get(f"https://directory.spineservices.nhs.uk/ORD/2-0-0/organisations/{c}", headers=H, timeout=60).json()["Organisation"]; g = j["GeoLoc"]["Location"]
            return j["Name"].title(), g.get("PostCode"), g.get("AddrLn1", "")
        except Exception as e: time.sleep(2)
    return None, None, None
rows = []
for c in P.index:
    n, pc, a1 = ods(c); rows.append((c, n, pc, a1))
D = pd.DataFrame(rows, columns=["code", "name", "postcode", "addr"]).set_index("code"); print("practices with postcode:", int(D.postcode.notna().sum()), "of", len(D))
pcs = [x for x in D.postcode.dropna().unique()]; geo = {}
for i in range(0, len(pcs), 100):
    j = requests.post("https://api.postcodes.io/postcodes", json={"postcodes": pcs[i:i+100]}, timeout=60).json()
    for it in j["result"]:
        if it["result"]: geo[it["query"]] = (it["result"]["latitude"], it["result"]["longitude"])
D["lat"] = D.postcode.map(lambda x: geo.get(x, (np.nan, np.nan))[0]); D["lon"] = D.postcode.map(lambda x: geo.get(x, (np.nan, np.nan))[1]); print("geocoded:", int(D.lat.notna().sum()))
f = pd.read_csv(R/"fingertips_93926.csv"); f = f[f["Parent Code"].eq("E38000146") & f["Time period"].eq("2024/25")].drop_duplicates("Area Code").set_index("Area Code")
f1 = pd.read_csv(R/"fingertips_93925.csv"); f1 = f1[f1["Parent Code"].eq("E38000146") & f1["Time period"].eq("2024/25")].drop_duplicates("Area Code").set_index("Area Code")
D["cov"] = f.Value.round(1); D["n"] = f.Denominator; D["cov18"] = f1.Value.round(1)
for v in ["income_dep", "pct_black", "pct_hh_no_english_adult"]: D[v] = P[v].round(2)
D["excluded"] = (D.n < 30)
D.to_csv(O/"map_practices.csv"); L.to_csv(O/"map_lsoa_table.csv", index=False); print(D.head(3).to_string())
