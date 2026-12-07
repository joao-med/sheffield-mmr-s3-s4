import pathlib

t = pathlib.Path("analysis/map_template.html")
h = t.read_text(encoding="utf-8")


def rep(a, b):
    global h
    assert a in h, "missing: " + a[:70]
    h = h.replace(a, b, 1)


rep("const GEO=__GEO__,CFG=__CFG__,PRAC=__PRAC__,LAB=__LAB__;let key='cov';", "const GEO=__GEO__,CFG=__CFG__,PRAC=__PRAC__,LAB=__LAB__,DIST=__DIST__;let key='cov';")
# dist is a view of its own: fixed classes like the coverage layer
rep("function sty(f){return {fillColor:colour(key,f.properties[key]),fillOpacity:.78,color:'#555',weight:.4};}",
    "function sty(f){if(key==='dist')return {fillColor:'#fff',fillOpacity:0,color:'#999',weight:.3};return {fillColor:colour(key,f.properties[key]),fillOpacity:.78,color:'#555',weight:.4};}")
rep("'<b>'+p.place+'</b><br>'+p.lsoa+' ('+p.code+')<table class=t>", "'<b>'+p.place+'</b><br>'+p.lsoa+' ('+p.code+'), postcode district '+p.dist+'<table class=t>")
# district layer (after the LSOA layer)
rep("var pg=L.layerGroup().addTo(map);", """function dsty(f){var p=f.properties;if(key==='dist')return {fill:true,fillColor:colour('dist',p.cov),fillOpacity:.8,color:'#000',weight:1.6};return {fill:false,color:'#222',weight:1.6};}
var dpoly=L.geoJSON(DIST,{style:dsty,onEachFeature:function(f,l){var p=f.properties;
 l.bindTooltip('<b>'+p.d+'</b><br>'+(p.prac?p.prac+' practice'+(p.prac>1?'s':'')+', '+p.kids+' children in the 2024/25 cohort<br>Two doses + booster: <b>'+fmt(p.cov)+'</b> (practices pooled)<br>One dose by 18 months: '+fmt(p.cov18)+'<br>Not fully vaccinated: '+p.nfv+'<br>Lowest practice: '+p.low:'No GP practice located in this district'),{sticky:true});
 l.on('click',function(){var b=l.getBounds();map.fitBounds(b,{maxZoom:14});l.bindPopup('<b>'+p.d+'</b><br>'+(p.list?p.list.split('; ').join('<br>'):'No practices')).openPopup();});}}).addTo(map);
var dlabs=L.layerGroup();DIST.features.forEach(function(f){var c=L.geoJSON(f).getBounds().getCenter();dlabs.addLayer(L.marker(c,{interactive:false,icon:L.divIcon({className:'',html:'<span class="dlab">'+f.properties.d+'</span>',iconSize:null})}));});dlabs.addTo(map);
var pg=L.layerGroup().addTo(map);""")
rep("function setKey(k){key=k;poly.setStyle(sty);legend();}", "function setKey(k){key=k;poly.setStyle(sty);dpoly.setStyle(dsty);legend();}")
# controls
rep('<label><input type="checkbox" id="pl"> Neighbourhood names (MSOA)</label>', '<label><input type="checkbox" id="dd" checked> Postcode district boundaries and names (S1, S2, ...)</label>\n<label><input type="checkbox" id="pl"> Neighbourhood names (MSOA)</label>')
rep("document.getElementById('pr').onchange=", "document.getElementById('dd').onchange=function(e){if(e.target.checked){dpoly.addTo(map);dlabs.addTo(map);}else{map.removeLayer(dpoly);map.removeLayer(dlabs);}};\ndocument.getElementById('pr').onchange=")
rep(".lab{background", ".dlab{font-size:13px;font-weight:800;color:#111;text-shadow:0 0 3px #fff,0 0 3px #fff,0 0 3px #fff;white-space:nowrap}.lab{background")
# search by district
rep("PRAC.forEach(function(r){if(r.lat)idx[r.n]=[r.lat,r.lon,16];});", "PRAC.forEach(function(r){if(r.lat)idx[r.n]=[r.lat,r.lon,16];});DIST.features.forEach(function(f){var c=L.geoJSON(f).getBounds().getCenter();idx['District '+f.properties.d]=[c.lat,c.lng,13];});")
rep('placeholder="Search a neighbourhood or practice"', 'placeholder="Search a district, neighbourhood or practice"')
rep("Hover or click an area for detail; zoom with the wheel.</div>", "District coverage pools the practices located in each postcode district (practice location, not residence), including practices with few children; district boundaries are approximate. Hover or click an area for detail; zoom with the wheel.</div>")
t.write_text(h, encoding="utf-8")
print("template ok")

m = pathlib.Path("analysis/15_maps.py")
s = m.read_text(encoding="utf-8")
assert "__DIST__" not in s
s = s.replace('for f in gj["features"]:\n    c = f["properties"]["code"]; f["properties"]["cov"]', 'for f in gj["features"]:\n    c = f["properties"]["code"]; f["properties"]["cov"]') if False else s
a = 'cfg["cov"]["labels"] = COVL'
assert a in s
s = s.replace(a, a + '\ncfg["dist"] = {"title": "Postcode district (S1, S2, ...): two MMR doses + booster, practices pooled (%)", "breaks": COVB, "pal": cfg["cov"]["pal"], "labels": COVL}')
b = '.replace("__LAB__", json.dumps(labels))'
assert b in s
s = s.replace(b, b + '.replace("__DIST__", (R/"districts_sheffield.geojson").read_text(encoding="utf-8"))')
c = 'for f in gj["features"]:'
i = s.index(c)
s = s[:i] + 'L2D = json.loads((R/"lsoa_district.json").read_text(encoding="utf-8"))\n' + s[i:]
d = 'f["properties"]["cov18"] = round(float(cov18.get(c, np.nan)), 1)'
assert d in s
s = s.replace(d, d + '\n    f["properties"]["dist"] = L2D.get(c, "")')
m.write_text(s, encoding="utf-8")
print("maps ok")
