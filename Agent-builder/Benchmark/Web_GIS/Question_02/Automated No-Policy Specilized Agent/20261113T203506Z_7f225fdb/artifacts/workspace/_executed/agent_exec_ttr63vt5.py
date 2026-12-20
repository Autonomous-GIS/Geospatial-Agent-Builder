import os, geopandas as gpd, json, math
from shapely.geometry import mapping
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE'])
parks=gpd.read_file(base/'park_property_footprints_nyc.gpkg')
ntas=gpd.read_file(base/'nta_brooklyn.gpkg')
sch=gpd.read_file(base/'schools_brooklyn.gpkg')
# Study boundary is Brooklyn only, explicitly indicated by borough code B in park source.
pb=parks[parks['borough'].astype(str).str.upper().eq('B')].copy()
# Assign each park property once to NTA containing its point-on-surface; retain unassigned in citywide view.
anchors=gpd.GeoDataFrame({'park_row':pb.index},geometry=pb.geometry.representative_point(),crs=pb.crs)
park_join=gpd.sjoin(anchors,ntas[['nta2020','ntaname','geometry']],how='left',predicate='within')
park_nta=dict(zip(park_join.park_row,park_join.nta2020))
sj=gpd.sjoin(sch,ntas[['nta2020','ntaname','geometry']],how='left',predicate='within')
school_nta=dict(zip(sj.index,sj.nta2020))
# GeoJSON factory with lightweight safe scalar properties
def scalar(v):
 if v is None: return None
 try:
  if hasattr(v,'item'): v=v.item()
 except: pass
 if isinstance(v,float) and (math.isnan(v) or math.isinf(v)): return None
 return v

def feature(geom,props):
 return {'type':'Feature','geometry':mapping(geom),'properties':{k:scalar(v) for k,v in props.items()}}
park_features=[]
for i,row in pb.iterrows():
 geom=row.geometry.simplify(0.000025,preserve_topology=True)
 acres=scalar(row.get('acres'))
 try: acres=float(acres) if acres not in ('',None) else None
 except: acres=None
 park_features.append(feature(geom,{'name':str(row.get('name311') or 'Unnamed park property'),'sign':str(row.get('signname') or ''),'class':str(row.get('class') or ''),'subcat':str(row.get('subcategory') or ''),'acres':acres,'address':str(row.get('address') or ''),'nta':scalar(park_nta.get(i)),'nta_name': (ntas.loc[ntas.nta2020.eq(park_nta.get(i)),'ntaname'].iloc[0] if park_nta.get(i) in set(ntas.nta2020) else None)}))
school_features=[]
for i,row in sch.iterrows():
 school_features.append(feature(row.geometry,{'name':str(row.get('Name') or 'Unnamed school'),'ats':str(row.get('ATS') or ''),'building':str(row.get('Building_C') or ''),'location':str(row.get('Location_C') or ''),'nta':scalar(school_nta.get(i)),'nta_name': (ntas.loc[ntas.nta2020.eq(school_nta.get(i)),'ntaname'].iloc[0] if school_nta.get(i) in set(ntas.nta2020) else None)}))
nta_features=[]
for _,row in ntas.iterrows():
 nta_features.append(feature(row.geometry.simplify(0.00001,preserve_topology=True),{'id':str(row.nta2020),'name':str(row.ntaname)}))
# Counts by assigned NTA (each park property counted once using interior anchor)
park_counts={str(k):int(v) for k,v in park_join.dropna(subset=['nta2020']).groupby('nta2020').size().items()}
school_counts={str(k):int(v) for k,v in sj.dropna(subset=['nta2020']).groupby('nta2020').size().items()}
data={'parks':{'type':'FeatureCollection','features':park_features},'schools':{'type':'FeatureCollection','features':school_features},'neighborhoods':{'type':'FeatureCollection','features':nta_features},'parkCounts':park_counts,'schoolCounts':school_counts}
js=json.dumps(data,separators=(',',':'),ensure_ascii=False)
html='''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Brooklyn Parks & Schools Explorer</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=" crossorigin="" />
<style>
:root{--ink:#18302d;--muted:#5b706b;--green:#176b52;--gold:#e8ad36;--paper:#fbfaf6;--line:#dce5df}*{box-sizing:border-box}body{margin:0;font:15px/1.45 system-ui,-apple-system,Segoe UI,Arial,sans-serif;color:var(--ink);background:var(--paper)}.app{height:100vh;min-height:540px;display:grid;grid-template-columns:350px 1fr}.panel{padding:24px 22px;overflow:auto;border-right:1px solid var(--line);background:white}.eyebrow{text-transform:uppercase;letter-spacing:.12em;font-size:11px;font-weight:700;color:var(--green)}h1{font-size:25px;line-height:1.12;margin:8px 0 8px}.intro{margin:0 0 18px;color:var(--muted);font-size:14px}.field{margin:14px 0}.field label,.section-title{display:block;font-weight:700;font-size:13px;margin-bottom:6px}select,input[type=search]{width:100%;font:inherit;padding:10px;border:1px solid #b9cbc2;border-radius:8px;background:white;color:var(--ink)}.mode{display:flex;gap:8px;margin:10px 0}.mode button,.reset{border:1px solid var(--line);border-radius:8px;padding:8px 11px;font:inherit;color:var(--ink);background:white;cursor:pointer}.mode button[aria-pressed=true]{color:white;background:var(--green);border-color:var(--green)}.stats{display:grid;grid-template-columns:1fr 1fr;gap:9px;margin:14px 0}.stat{border-radius:10px;background:#f0f6f2;padding:12px}.stat strong{display:block;font-size:23px;color:var(--green)}.stat span{font-size:12px;color:var(--muted)}.checks{display:grid;gap:9px;margin:15px 0;padding:12px;border:1px solid var(--line);border-radius:9px}.checks label{display:flex;align-items:center;gap:8px;cursor:pointer}.checks input{accent-color:var(--green)}.note{font-size:12px;color:var(--muted);margin:14px 0}.legend{display:flex;align-items:center;gap:8px;font-size:12px;margin:6px 0}.swatch{width:15px;height:15px;border-radius:3px;background:#27865d;border:1px solid #176b52}.dot{width:12px;height:12px;background:#e9a72c;border:2px solid white;border-radius:50%;box-shadow:0 0 0 1px #b1811e}.mapwrap{position:relative;min-width:0}#map{height:100%;width:100%;background:#e9eee8}.map-label{position:absolute;z-index:500;right:12px;top:12px;background:#fffF;padding:7px 10px;border-radius:7px;box-shadow:0 1px 6px #0002;font-size:12px}.leaflet-popup-content{line-height:1.5}.popup-title{font-weight:700;font-size:14px;margin-bottom:4px}.small{font-size:12px;color:#556862}.reset{width:100%;margin-top:5px}.reset:hover,.mode button:hover{filter:brightness(.97)}:focus-visible{outline:3px solid #f1b83e;outline-offset:2px}@media(max-width:760px){.app{height:auto;min-height:100vh;grid-template-columns:1fr;grid-template-rows:auto 58vh}.panel{border-right:0;border-bottom:1px solid var(--line);padding:18px}.mapwrap{min-height:430px}}
</style></head><body><main class="app"><aside class="panel" aria-label="Map controls"><div class="eyebrow">Neighborhood guide · Brooklyn, NYC</div><h1>Parks & schools</h1><p class="intro">Explore public park-property footprints and school locations across Brooklyn, or focus on one neighborhood.</p>
<div class="field"><span class="section-title">Map view</span><div class="mode"><button id="cityBtn" type="button" aria-pressed="true">Brooklyn-wide</button><button id="hoodBtn" type="button" aria-pressed="false">Neighborhood</button></div></div>
<div class="field"><label for="hood">Neighborhood</label><select id="hood"><option value="">All Brooklyn</option></select></div>
<div class="stats" aria-live="polite"><div class="stat"><strong id="parkNum">—</strong><span>park properties</span></div><div class="stat"><strong id="schoolNum">—</strong><span>school locations</span></div></div>
<div class="checks" aria-label="Map layers"><label><input id="parksToggle" type="checkbox" checked> Park properties</label><label><input id="schoolsToggle" type="checkbox" checked> Schools</label><label><input id="hoodToggle" type="checkbox" checked> Neighborhood outlines</label></div>
<div class="field"><label for="search">Find a park or school</label><input type="search" id="search" placeholder="Type a name, then press Enter" autocomplete="off"><div id="searchMsg" class="small" aria-live="polite"></div></div>
<div class="legend"><span class="swatch"></span> Park property footprint</div><div class="legend"><span class="dot"></span> School location</div>
<button class="reset" id="reset">Reset to Brooklyn-wide view</button>
<p class="note"><b>Read this carefully:</b> park properties are land records, not a guarantee of public access or current amenities. Counts are property/location records—not unique campuses, acreage totals, school quality, or service coverage. Neighborhood park counts assign each park once by its point-on-surface; 9 Brooklyn park records could not be assigned to an NTA and appear only in the Brooklyn-wide view.</p>
<p class="note">Data supplied with this explorer: NYC park-property footprints, Brooklyn 2020 Neighborhood Tabulation Areas (NTAs), and Brooklyn school locations. Source dates and update cadence were not provided. Map tiles and Leaflet load from the internet; the data are embedded in this file.</p></aside><section class="mapwrap" aria-label="Interactive map"><div id="map" role="application" aria-label="Interactive map of Brooklyn park properties, schools, and neighborhoods"></div><div class="map-label" id="mapLabel">Brooklyn-wide view</div></section></main>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" integrity="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=" crossorigin=""></script>
<script>
const DATA=__DATA__;
const map=L.map('map',{preferCanvas:true,zoomControl:true}).setView([40.66,-73.95],11);
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'}).addTo(map);
const green='#23835c', gold='#e9a72c';
function safePopup(title,lines){const box=document.createElement('div');const h=document.createElement('div');h.className='popup-title';h.textContent=title;box.appendChild(h);lines.filter(x=>x[1]!==null&&x[1]!==undefined&&x[1]!=='').forEach(x=>{const d=document.createElement('div');d.className='small';d.textContent=x[0]+': '+x[1];box.appendChild(d)});return box}
let hoodLayer=L.geoJSON(DATA.neighborhoods,{style:f=>({color:'#72867f',weight:1,fillColor:'#d6e5db',fillOpacity:0.08}),onEachFeature:(f,l)=>l.bindPopup(safePopup(f.properties.name,[['NTA',f.properties.id]]))}).addTo(map);
let selectedLayer=null, parksLayer=L.geoJSON(null,{style:{color:'#176b52',weight:1,fillColor:green,fillOpacity:.55},onEachFeature:(f,l)=>l.bindPopup(safePopup(f.properties.name,[['Type',f.properties.subcat||f.properties.class],['Approx. acres',f.properties.acres],['Address',f.properties.address],['Neighborhood',f.properties.nta_name]]))});
let schoolsLayer=L.geoJSON(null,{pointToLayer:(f,ll)=>L.circleMarker(ll,{radius:5,color:'#9a6d17',weight:1,fillColor:gold,fillOpacity:.94}),onEachFeature:(f,l)=>l.bindPopup(safePopup(f.properties.name,[['Building code',f.properties.building],['Location code',f.properties.location],['Neighborhood',f.properties.nta_name]]))});
const sel=document.getElementById('hood'), $=id=>document.getElementById(id);
DATA.neighborhoods.features.slice().sort((a,b)=>a.properties.name.localeCompare(b.properties.name)).forEach(f=>{let o=document.createElement('option');o.value=f.properties.id;o.textContent=f.properties.name;sel.appendChild(o)});
function selected(){return sel.value}
function render(){const id=selected();const p=DATA.parks.features.filter(f=>!id||f.properties.nta===id);const s=DATA.schools.features.filter(f=>!id||f.properties.nta===id);parksLayer.clearLayers();schoolsLayer.clearLayers();parksLayer.addData({type:'FeatureCollection',features:p});schoolsLayer.addData({type:'FeatureCollection',features:s});if(map.hasLayer(parksLayer)){}else if($('parksToggle').checked)parksLayer.addTo(map);if(map.hasLayer(schoolsLayer)){}else if($('schoolsToggle').checked)schoolsLayer.addTo(map);$('parkNum').textContent=id?(DATA.parkCounts[id]||0):DATA.parks.features.length;$('schoolNum').textContent=id?(DATA.schoolCounts[id]||0):DATA.schools.features.length;$('cityBtn').setAttribute('aria-pressed',String(!id));$('hoodBtn').setAttribute('aria-pressed',String(!!id));$('mapLabel').textContent=id?sel.options[sel.selectedIndex].text+' neighborhood view':'Brooklyn-wide view';if(selectedLayer){map.removeLayer(selectedLayer);selectedLayer=null}if(id){const feat=DATA.neighborhoods.features.find(f=>f.properties.id===id);selectedLayer=L.geoJSON(feat,{style:{color:'#d58e14',weight:3,fillColor:'#efc66c',fillOpacity:.13},interactive:false}).addTo(map);map.fitBounds(selectedLayer.getBounds(),{padding:[18,18]})}else{const all=L.geoJSON(DATA.neighborhoods);map.fitBounds(all.getBounds(),{padding:[12,12]})}if(!$('hoodToggle').checked&&map.hasLayer(hoodLayer))map.removeLayer(hoodLayer);if($('hoodToggle').checked&&!map.hasLayer(hoodLayer))hoodLayer.addTo(map)}
sel.addEventListener('change',render);$('cityBtn').addEventListener('click',()=>{sel.value='';render()});$('hoodBtn').addEventListener('click',()=>{if(!sel.value){sel.focus();$('mapLabel').textContent='Choose a neighborhood to zoom in'}else render()});$('parksToggle').addEventListener('change',e=>e.target.checked?parksLayer.addTo(map):map.removeLayer(parksLayer));$('schoolsToggle').addEventListener('change',e=>e.target.checked?schoolsLayer.addTo(map):map.removeLayer(schoolsLayer));$('hoodToggle').addEventListener('change',e=>e.target.checked?hoodLayer.addTo(map):map.removeLayer(hoodLayer));$('reset').addEventListener('click',()=>{sel.value='';$('search').value='';$('searchMsg').textContent='';render()});
$('search').addEventListener('keydown',e=>{if(e.key!=='Enter')return;const q=e.target.value.trim().toLocaleLowerCase();if(!q)return;const id=selected();const matches=[...DATA.parks.features.map(f=>({f,kind:'park'})),...DATA.schools.features.map(f=>({f,kind:'school'}))].filter(x=>(!id||x.f.properties.nta===id)&&x.f.properties.name.toLocaleLowerCase().includes(q));if(!matches.length){$('searchMsg').textContent='No matching feature in this view.';return}const x=matches[0];$('searchMsg').textContent=matches.length>1?`${matches.length} matches; showing first.`:'1 match';const layer=x.kind==='park'?parksLayer:schoolsLayer;if(!map.hasLayer(layer)){(x.kind==='park'?$('parksToggle'):$('schoolsToggle')).checked=true;layer.addTo(map)}const found=[];layer.eachLayer(l=>{if(l.feature&&l.feature.properties.name===x.f.properties.name&&l.feature.properties.nta===x.f.properties.nta)found.push(l)});if(found.length){const l=found[0];if(l.getBounds)map.fitBounds(l.getBounds(),{maxZoom:16});else map.setView(l.getLatLng(),16);l.openPopup()}});
render();
</script></body></html>'''.replace('__DATA__',js)
path=out/'brooklyn_parks_schools_explorer.html'; path.write_text(html,encoding='utf-8')
print('created',path,'bytes',path.stat().st_size)
print('features parks/schools/neighborhoods',len(park_features),len(school_features),len(nta_features))
print('assigned park counts',sum(park_counts.values()),'unassigned',len(park_features)-sum(park_counts.values()),'schools assigned',sum(school_counts.values()))
print('Brooklyn neighborhood total counts:',sum(park_counts.values()),sum(school_counts.values()))
