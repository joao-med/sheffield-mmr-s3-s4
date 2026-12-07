import pathlib

t = pathlib.Path("analysis/map_template.html")
h = t.read_text(encoding="utf-8")


def rep(a, b):
    global h
    assert a in h, "missing: " + a[:70]
    h = h.replace(a, b, 1)


# panel + css
rep("<div class=\"panel\" id=\"leg\">", "<div class=\"panel\" id=\"pie\" style=\"display:none\"><button class=\"tg\" id=\"pieclose\" title=\"Close\">&times;</button><div id=\"piebody\"></div></div>\n<div class=\"panel\" id=\"leg\">")
rep(".lab{background", "#pie{bottom:24px;right:10px;width:290px;font-size:12px}#pie svg{display:block;margin:4px auto}#pie td{padding:1px 6px 1px 0}.lab{background")
# data in the script
rep("let key='cov';", "let key='cov';const ETH=[['White British','#9aa5b1'],['Other White (incl. Irish, Roma, Traveller)','#5d6d7e'],['Pakistani','#e67e22'],['Bangladeshi','#f4d03f'],['Other Asian (Indian, Chinese, other)','#8e5a3c'],['Black (African, Caribbean, other)','#6c3483'],['Mixed or multiple','#2e86c1'],['Arab and other ethnic group','#17a589']];")
# pie function + click handler
rep("var poly=L.geoJSON(GEO,", """function pieSVG(v,c,s){var tot=v.reduce(function(a,b){return a+b;},0),r=s/2,a0=-Math.PI/2,o='<svg width="'+s+'" height="'+s+'" viewBox="0 0 '+s+' '+s+'">';
 v.forEach(function(x,i){if(x<=0)return;var fr=x/tot;if(fr>=0.9999){o+='<circle cx="'+r+'" cy="'+r+'" r="'+r+'" fill="'+c[i]+'"/>';return;}var a1=a0+fr*2*Math.PI,x0=r+r*Math.cos(a0),y0=r+r*Math.sin(a0),x1=r+r*Math.cos(a1),y1=r+r*Math.sin(a1);
  o+='<path d="M'+r+','+r+' L'+x0+','+y0+' A'+r+','+r+' 0 '+(fr>0.5?1:0)+' 1 '+x1+','+y1+' Z" fill="'+c[i]+'" stroke="#fff" stroke-width="1"><title>'+ETH[i][0]+': '+(fr*100).toFixed(1)+'%</title></path>';a0=a1;});return o+'</svg>';}
var sel=null;
function showPie(p,l){if(sel)poly.resetStyle(sel);sel=l;l.setStyle({weight:2.5,color:'#000'});var v=p.eth,t=v.reduce(function(a,b){return a+b;},0),h='<b>'+p.place+'</b><br>'+p.lsoa+' ('+p.code+'), district '+p.dist+'<br>Ethnic group of residents (Census 2021), '+p.pop+' people'+pieSVG(v,ETH.map(function(e){return e[1];}),150)+'<table>';
 ETH.forEach(function(e,i){h+='<tr><td><span class=sw style="background:'+e[1]+'"></span></td><td>'+e[0]+'</td><td style="text-align:right">'+(v[i]/t*100).toFixed(1)+'%</td></tr>';});
 document.getElementById('piebody').innerHTML=h+'</table>';document.getElementById('pie').style.display='block';}
var poly=L.geoJSON(GEO,""")
rep("l.on('mouseout',function(){poly.resetStyle(l);});l.on('click',function(){map.fitBounds(l.getBounds(),{maxZoom:15});});", "l.on('mouseout',function(){if(l!==sel)poly.resetStyle(l);});l.on('click',function(){showPie(p,l);});")
rep("document.getElementById('pr').onchange=", "document.getElementById('pieclose').onclick=function(){document.getElementById('pie').style.display='none';if(sel){poly.resetStyle(sel);sel=null;}};\ndocument.getElementById('pr').onchange=")
rep("Hover or click an area for detail; zoom with the wheel.</div>", "Hover an area for detail; click it to see its ethnic composition as a pie chart; zoom with the wheel.</div>")
t.write_text(h, encoding="utf-8")
print("template ok")

m = pathlib.Path("analysis/15_maps.py")
s = m.read_text(encoding="utf-8")
assert "census_ethnic.csv" not in s
a = 'L2D = json.loads('
assert a in s
add = '''E = pd.read_csv(R/"census_ethnic.csv")
E = E.pivot_table(index="GEOGRAPHY_CODE", columns="C2021_ETH_20_NAME", values="OBS_VALUE", aggfunc="first")
BL = "Black, Black British, Black Welsh, Caribbean or African"
AS = "Asian, Asian British or Asian Welsh"
ETHV = pd.DataFrame({"wb": E["White: English, Welsh, Scottish, Northern Irish or British"],
                     "ow": E["White: Irish"] + E["White: Gypsy or Irish Traveller"] + E["White: Roma"] + E["White: Other White"],
                     "pk": E[AS + ": Pakistani"], "bd": E[AS + ": Bangladeshi"], "oa": E[AS + ": Indian"] + E[AS + ": Chinese"] + E[AS + ": Other Asian"],
                     "bk": E[BL], "mx": E["Mixed or Multiple ethnic groups"], "ar": E["Other ethnic group"]})
assert (ETHV.sum(axis=1) == E["Total: All usual residents"]).all(), "ethnic groups do not add up to the total"
'''
s = s.replace(a, add + a, 1)
b = 'f["properties"]["dist"] = L2D.get(c, "")'
assert b in s
s = s.replace(b, b + '\n    f["properties"]["eth"] = [int(x) for x in ETHV.loc[c].values]')
m.write_text(s, encoding="utf-8")
print("maps ok")
