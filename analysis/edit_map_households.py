import pathlib

m = pathlib.Path("analysis/15_maps.py")
s = m.read_text(encoding="utf-8")
assert "census_hhsize" not in s


def rep(a, b):
    global s
    assert a in s, "missing: " + a[:70]
    s = s.replace(a, b, 1)


# extra census variables per LSOA (map only, not used in the analysis)
a = 'L2D = json.loads('
add = '''def piv(name):
    d = pd.read_csv(R/f"census_{name}.csv")
    col = [c for c in d.columns if c.startswith("C2021") and c.endswith("NAME")][0]
    return d.pivot_table(index="GEOGRAPHY_CODE", columns=col, values="OBS_VALUE", aggfunc="first")


AG, HS, HC = piv("age5"), piv("hhsize"), piv("hhcomp")
K04 = AG["Aged 4 years and under"] / AG["Total"] * 100
HH5 = (HS["5 people in household"] + HS["6 people in household"] + HS["7 people in household"] + HS["8 or more people in household"]) / HS["Total: All households"] * 100
DEPK = (HC["Single family household: Married or civil partnership couple: Dependent children"] + HC["Single family household: Cohabiting couple family: With dependent children"]
        + HC["Single family household: Lone parent family: With dependent children"] + HC["Other household types: With dependent children"]) / HC["Total: All households"] * 100
'''
rep(a, add + a)
b = 'f["properties"]["eth"] = [int(x) for x in ETHV.loc[c].values]'
rep(b, b + '\n    f["properties"]["k04"] = round(float(K04[c]), 1)\n    f["properties"]["hh5"] = round(float(HH5[c]), 1)\n    f["properties"]["dk"] = round(float(DEPK[c]), 1)')
# interactive-only layers
c = 'cfg["cov"]["breaks"] = COVB'
rep(c, '''EXTRA = {"k04": ("Residents aged 0 to 4 (% of residents, Census 2021)", ["#fff5eb", "#fdd0a2", "#fdae6b", "#f16913", "#a63603"]),
         "hh5": ("Households with 5 or more people (%, Census 2021)", ["#f6f1e7", "#e6d3a3", "#d4a959", "#b97b2b", "#7a4a12"]),
         "dk": ("Households with dependent children (%, Census 2021)", ["#f0f9e8", "#bae4bc", "#7bccc4", "#43a2ca", "#0868ac"])}
for k, (ttl, pal) in EXTRA.items():
    cfg[k] = {"title": ttl, "breaks": brk(k), "pal": pal}
''' + c)
m.write_text(s, encoding="utf-8")

t = pathlib.Path("analysis/map_template.html")
h = t.read_text(encoding="utf-8")
x = "<tr><td>Muslim residents</td><td>'+fmt(p.muslim)+'</td></tr>"
assert x in h
h = h.replace(x, x + "<tr><td>Residents aged 0 to 4</td><td>'+fmt(p.k04)+'</td></tr><tr><td>Households with 5+ people</td><td>'+fmt(p.hh5)+'</td></tr><tr><td>Households with dependent children</td><td>'+fmt(p.dk)+'</td></tr>", 1)
t.write_text(h, encoding="utf-8")
print("ok")
