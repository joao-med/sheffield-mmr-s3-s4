import requests, pandas as pd, pathlib, sys, time
M = pathlib.Path(sys.argv[1]); R = M/"data"/"raw"
H = {"User-Agent": "Mozilla/5.0"}
im = pd.read_csv(R/"imd2025_lsoa.csv")
sh = im[im["Local Authority District name (2024)"].eq("Sheffield")]["LSOA code (2021)"].tolist()
print("Sheffield LSOAs", len(sh))
# find age dataset id
r = requests.get("https://www.nomisweb.co.uk/api/v01/dataset/def.sdmx.json?search=*TS007A*", headers=H, timeout=60)
age = [(d["id"], d["name"]["value"]) for d in r.json()["structure"]["keyfamilies"]["keyfamily"]]
print(age)
sets = {"ethnic": "NM_2041_1", "religion": "NM_2049_1", "language": "NM_2044_1", "tenure": "NM_2072_1"}
for a, n in age:
    if n.startswith("TS007A"): sets["age5"] = a
for k, ds in sets.items():
    out = []
    for i in range(0, len(sh), 100):  # chunks keep the URL short
        u = f"https://www.nomisweb.co.uk/api/v01/dataset/{ds}.data.csv?geography={','.join(sh[i:i+100])}&measures=20100"
        for t in range(3):
            try:
                x = requests.get(u, headers=H, timeout=120); x.raise_for_status(); break
            except Exception as e: print("retry", k, e); time.sleep(5)
        out.append(pd.read_csv(pd.io.common.StringIO(x.text)))
    d = pd.concat(out); d.to_csv(R/f"census_{k}.csv", index=False); print(k, ds, d.shape, d.columns.tolist()[:8])
