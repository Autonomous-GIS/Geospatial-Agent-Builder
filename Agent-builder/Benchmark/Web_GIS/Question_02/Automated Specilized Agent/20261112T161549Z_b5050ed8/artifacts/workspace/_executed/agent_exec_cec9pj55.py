import geopandas as gpd, pandas as pd, json, os, html, math
from pathlib import Path
from shapely.geometry import mapping
from shapely.ops import transform
from pyproj import Transformer

workspace=Path(os.environ['AGENT_WORKSPACE'])
data=Path(os.environ['AGENT_DATA_DIR'])
parks=gpd.read_file(data/'park_property_footprints_nyc.gpkg')
parks=parks[parks['borough'].astype(str)=='B'].copy().reset_index(drop=True)
ntas=gpd.read_file(data/'nta_brooklyn.gpkg').copy().reset_index(drop=True)
schools=gpd.read_file(data/'schools_brooklyn.gpkg').copy().reset_index(drop=True)
assert len(parks)==628 and len(ntas)==69 and len(schools)==600
assert str(parks.crs).upper().endswith('4326') and str(ntas.crs).upper().endswith('4326') and str(schools.crs).upper().endswith('4326')
# Assign each park property feature to exactly one NTA by largest area of polygon overlap.
p2263=parks.to_crs('EPSG:2263'); n2263=ntas.to_crs('EPSG:2263')
spatial=gpd.sjoin(p2263[['geometry']], n2263[['nta2020','ntaname','geometry']], how='left', predicate='intersects')
assign={}
for idx,grp in spatial.groupby(level=0):
    candidates=[]
    geom=p2263.loc[idx].geometry
    for _,row in grp.dropna(subset=['nta2020']).iterrows():
        nta_idx=int(row.name_right)
        overlap=geom.intersection(n2263.loc[nta_idx].geometry).area
        candidates.append((overlap,str(n2263.loc[nta_idx,'nta2020']),str(n2263.loc[nta_idx,'ntaname'])))
    if not candidates: raise ValueError(f'Unassigned park {idx}')
    candidates.sort(key=lambda t:(-t[0],t[1]))
    assign[idx]=(candidates[0][1],candidates[0][2])
assert len(assign)==628
parks['nta_code']=[assign[i][0] for i in range(len(parks))]
parks['nta_name']=[assign[i][1] for i in range(len(parks))]
# School points are allocated to the NTA containing the point.
sjoin_s=gpd.sjoin(schools[['geometry']],ntas[['nta2020','ntaname','geometry']],how='left',predicate='within')
if sjoin_s.nta2020.isna().any():
    raise ValueError(f"unassigned school records: {sjoin_s.nta2020.isna().sum()}")
school_assign={int(i):(str(row.nta2020),str(row.ntaname)) for i,row in sjoin_s.iterrows()}
schools['nta_code']=[school_assign[i][0] for i in range(len(schools))]
schools['nta_name']=[school_assign[i][1] for i in range(len(schools))]
# Neighborhood summaries are exact record counts using the stated one-to-one allocation.
p_counts=parks.groupby('nta_code').size().to_dict()
s_counts=schools.groupby('nta_code').size().to_dict()
# Use state-plane feet for area-based assignment and display-only clipping/simplification.
back=Transformer.from_crs('EPSG:2263','EPSG:4326',always_xy=True).transform
nta_features=[]
for i,row in ntas.iterrows():
    geom=n2263.loc[i].geometry.simplify(30,preserve_topology=True)
    geom=transform(back,geom)
    code=str(row.nta2020)
    props={'code':code,'name':str(row.ntaname),'abbr':str(row.ntaabbrev),'parks':int(p_counts.get(code,0)),'schools':int(s_counts.get(code,0))}
    nta_features.append({'type':'Feature','id':code,'properties':props,'geometry':mapping(geom)})
park_features=[]
for i,row in parks.iterrows():
    ni=next(j for j,r in ntas.iterrows() if str(r.nta2020)==row.nta_code)
    # Clip detail representation to the assigned NTA; source totals/attributes remain unaltered.
    clipped=p2263.loc[i].geometry.intersection(n2263.loc[ni].geometry)
    clipped=clipped.simplify(5,preserve_topology=True)
    clipped=transform(back,clipped)
    if clipped.is_empty: raise ValueError(f'empty clipped park geometry {i}')
    pname=str(row.get('name311') or row.get('signname') or 'Unnamed park property')
    props={'uid':str(row.get('globalid') or f'park-{i}'),'name':pname,'type':str(row.get('typecategory') or 'Type not stated'),'address':str(row.get('address') or ''),'location':str(row.get('location') or ''),'acres':(float(pd.to_numeric(row.get('acres'),errors='coerce')) if pd.notna(pd.to_numeric(row.get('acres'),errors='coerce')) else None),'nta_code':row.nta_code,'nta_name':row.nta_name,'gisobjid':str(row.get('gisobjid') or '')}
    park_features.append({'type':'Feature','id':props['uid'],'properties':props,'geometry':mapping(clipped)})
school_features=[]
for i,row in schools.iterrows():
    props={'uid':str(row.ATS),'name':str(row.Name or 'Unnamed school'),'ats':str(row.ATS),'building':str(row.Building_C or ''),'nta_code':row.nta_code,'nta_name':row.nta_name,'geographic':str(row.Geographic or '')}
    school_features.append({'type':'Feature','id':props['uid'],'properties':props,'geometry':mapping(row.geometry)})

def fc(features): return {'type':'FeatureCollection','features':features}
data_obj={'ntas':fc(nta_features),'parks':fc(park_features),'schools':fc(school_features)}
encoded=json.dumps(data_obj,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')

html_doc=r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Explore Brooklyn neighborhood counts and locations of NYC park-property records and school locations.">
<title>Brooklyn parks + schools explorer</title>
<link rel="preconnect" href="https://unpkg.com"><link rel="preconnect" href="https://basemaps.cartocdn.com">
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=" crossorigin="">
<style>
:root{--ink:#172c2b;--muted:#647270;--paper:#f7f7f2;--card:#fff;--line:#e3e7df;--green:#247a59;--park:#2f8a5f;--orange:#cf633d;--accent:#175e49;--shadow:0 9px 28px rgba(31,55,45,.08)}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font-family:Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif}button,input,select{font:inherit}button:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #e59a62;outline-offset:2px}.topbar{height:76px;background:#fff;border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;padding:0 26px;gap:16px}.brand{display:flex;align-items:center;gap:12px}.brandmark{width:38px;height:38px;border-radius:12px;background:#e8f2e9;display:grid;place-items:center;color:var(--accent);font-size:22px}.brand h1{font-size:18px;margin:0;font-weight:750;letter-spacing:-.025em}.brand p{margin:2px 0 0;font-size:11px;color:var(--muted);letter-spacing:.12em;text-transform:uppercase}.topnote{font-size:12px;color:#536460;background:#f2f5ef;border:1px solid #e5eae1;border-radius:999px;padding:8px 12px;white-space:nowrap}.layout{height:calc(100vh - 76px);min-height:610px;display:grid;grid-template-columns:365px minmax(0,1fr);gap:0}.sidebar{background:#fff;border-right:1px solid var(--line);padding:20px 18px;overflow-y:auto;z-index:500}.eyebrow{color:var(--green);font-size:10px;font-weight:800;letter-spacing:.16em;text-transform:uppercase}.hero{padding:2px 2px 14px}.hero h2{font-size:27px;line-height:1.07;letter-spacing:-.045em;margin:8px 0 8px;max-width:300px}.hero p{font-size:13px;line-height:1.48;color:var(--muted);margin:0}.summary-grid{display:grid;grid-template-columns:1fr 1fr;gap:9px;margin:2px 0 17px}.metric-card{background:#f7f8f4;border:1px solid #ecefe8;border-radius:13px;padding:12px 12px 11px}.metric-card strong{display:block;font-size:23px;letter-spacing:-.04em;font-variant-numeric:tabular-nums}.metric-card span{display:block;color:#687672;font-size:10px;line-height:1.3;margin-top:4px}.field-label{display:block;font-weight:750;font-size:11px;letter-spacing:.03em;margin:0 0 6px}.control{width:100%;border:1px solid #dce3db;background:#fff;border-radius:9px;padding:10px 11px;color:var(--ink);font-size:13px}.selectrow{display:flex;gap:7px}.selectrow select{flex:1;min-width:0}.button{border:0;border-radius:9px;background:var(--accent);color:white;padding:10px 13px;font-weight:700;font-size:12px;cursor:pointer}.button.secondary{color:var(--accent);background:#eaf3ed;border:1px solid #d7e7db}.button:hover{filter:brightness(.96)}.section{border-top:1px solid var(--line);margin-top:17px;padding-top:14px}.section-head{display:flex;align-items:center;justify-content:space-between;margin-bottom:9px}.section h3{font-size:13px;margin:0;font-weight:760}.tiny-note{font-size:10px;color:var(--muted);line-height:1.45;margin:7px 0 0}.search-wrap{position:relative}.search-results{display:none;border:1px solid var(--line);border-radius:9px;overflow:hidden;margin-top:5px;max-height:250px;overflow-y:auto;background:white}.search-results.open{display:block}.search-result{width:100%;display:block;text-align:left;padding:9px 10px;border:0;border-bottom:1px solid #edf0eb;background:#fff;cursor:pointer;color:var(--ink)}.search-result:last-child{border-bottom:0}.search-result:hover{background:#f3f7f1}.search-result strong{display:block;font-size:12px}.search-result span{font-size:10px;color:var(--muted)}.metric-select{width:auto;padding:6px 8px;font-size:11px}.rank-list,.entity-list{display:flex;flex-direction:column;gap:4px;max-height:290px;overflow-y:auto;padding-right:2px}.rank-item,.entity-item{width:100%;display:flex;align-items:center;gap:9px;text-align:left;border:0;border-radius:8px;background:white;padding:7px 8px;cursor:pointer;color:var(--ink)}.rank-item:hover,.entity-item:hover{background:#f1f6ef}.rank-no{width:23px;height:23px;border-radius:7px;background:#eaf2e9;color:var(--accent);font-size:10px;font-weight:800;display:grid;place-items:center;flex:none}.rank-copy{flex:1;min-width:0}.rank-copy strong,.entity-copy strong{display:block;font-size:11px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.rank-copy span,.entity-copy span{display:block;font-size:10px;color:var(--muted);margin-top:2px}.rank-value{font-variant-numeric:tabular-nums;font-size:12px;font-weight:750}.entity-item .dot{width:10px;height:10px;border-radius:50%;background:var(--park);flex:none}.entity-item.school .dot{background:var(--orange)}.entity-copy{min-width:0;flex:1}.empty{font-size:12px;color:var(--muted);padding:12px 4px}.layer-row{display:flex;gap:14px;flex-wrap:wrap}.layer-row label{display:flex;align-items:center;gap:6px;font-size:12px;color:#374b47;cursor:pointer}.layer-row input{accent-color:var(--green);width:15px;height:15px}.caveat{background:#fff8e9;border:1px solid #f0e5c7;border-radius:10px;padding:10px 11px;font-size:10px;line-height:1.48;color:#5d5542;margin-top:16px}.caveat strong{color:#443e30}.source{font-size:10px;line-height:1.5;color:#79827c;margin:12px 2px 2px}.map-shell{position:relative;min-width:0;min-height:0;background:#e6e9df}.map-top{position:absolute;left:18px;right:18px;top:16px;z-index:450;display:flex;justify-content:space-between;align-items:flex-start;pointer-events:none;gap:8px}.map-title{background:rgba(255,255,255,.96);border:1px solid rgba(218,225,216,.9);box-shadow:var(--shadow);border-radius:11px;padding:9px 12px;pointer-events:auto;max-width:min(460px,65vw)}.map-title strong{display:block;font-size:12px}.map-title span{display:block;color:#68746f;font-size:10px;margin-top:3px}.map-chip{background:rgba(255,255,255,.96);box-shadow:var(--shadow);border:1px solid rgba(218,225,216,.9);border-radius:999px;padding:9px 12px;font-size:10px;color:#41534d;pointer-events:auto;white-space:nowrap}#map{position:absolute;inset:0}.legend{position:absolute;right:18px;bottom:24px;z-index:450;background:rgba(255,255,255,.96);box-shadow:var(--shadow);border:1px solid #e1e6dd;border-radius:11px;padding:11px 13px;min-width:170px}.legend-title{font-size:10px;font-weight:800;margin-bottom:7px}.legend-row{display:flex;align-items:center;gap:7px;font-size:10px;color:#586660;margin:4px 0}.swatch{width:13px;height:11px;border:1px solid rgba(40,60,45,.12);border-radius:3px}.map-error{position:absolute;z-index:600;inset:20px;display:grid;place-items:center;background:#fff;border:1px solid var(--line);border-radius:14px;padding:25px;text-align:center}.map-error[hidden]{display:none}.leaflet-control-attribution{font-size:9px!important}.leaflet-popup-content{font:12px/1.5 inherit;min-width:165px}.popup-title{font-weight:800;font-size:13px;color:#173c31}.popup-meta{color:#596a64;margin-top:3px}.popup-tag{display:inline-block;background:#edf4ec;color:#2f694e;border-radius:4px;padding:2px 5px;font-size:10px;margin-top:5px}.sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}
@media(max-width:900px){.layout{grid-template-columns:320px minmax(0,1fr)}.sidebar{padding:16px 14px}.hero h2{font-size:24px}.topbar{padding:0 18px}}
@media(max-width:700px){.topbar{height:68px;padding:0 14px}.topnote{display:none}.brand h1{font-size:16px}.layout{height:auto;min-height:0;display:flex;flex-direction:column}.sidebar{order:1;border-right:0;border-bottom:1px solid var(--line);overflow:visible;padding:17px 15px}.map-shell{order:0;height:56vh;min-height:390px}.hero h2{max-width:none}.summary-grid{margin-bottom:12px}.section{margin-top:13px;padding-top:11px}.rank-list,.entity-list{max-height:210px}.map-top{left:9px;right:9px;top:9px}.map-title{padding:8px 9px}.map-chip{padding:8px 9px;font-size:9px}.legend{right:9px;bottom:17px}.map-title span{max-width:200px}}
</style>
</head>
<body>
<header class="topbar"><div class="brand"><div class="brandmark" aria-hidden="true">⌖</div><div><h1>Brooklyn parks + schools</h1><p>Neighborhood explorer</p></div></div><div class="topnote">Browse borough-wide · zoom to a neighborhood</div></header>
<main class="layout">
<aside class="sidebar" aria-label="Explorer controls and feature lists">
  <div class="hero"><div class="eyebrow" id="modeLabel">Brooklyn overview</div><h2 id="sideTitle">Find green space. Find schools.</h2><p id="sideIntro">Compare park-property records and school locations across Brooklyn neighborhoods, then open a neighborhood for mapped details.</p></div>
  <div class="summary-grid" aria-live="polite"><div class="metric-card"><strong id="totalParks">628</strong><span>Brooklyn park-property records</span></div><div class="metric-card"><strong id="totalSchools">600</strong><span>school location records</span></div></div>
  <label class="field-label" for="neighborhoodSelect">Neighborhood</label><div class="selectrow"><select class="control" id="neighborhoodSelect" aria-label="Choose a Brooklyn neighborhood"><option value="">Brooklyn overview</option></select><button class="button secondary" id="overviewBtn" type="button" title="Return to Brooklyn overview">Overview</button></div>
  <div class="section"><label class="field-label" for="searchInput">Search parks or schools</label><div class="search-wrap"><input class="control" id="searchInput" type="search" placeholder="Name, address or school code" autocomplete="off" aria-controls="searchResults" aria-expanded="false"><div class="search-results" id="searchResults" role="listbox" aria-label="Search results"></div></div><p class="tiny-note">Choose a result to open its neighborhood and locate the feature.</p></div>
  <div class="section" id="overviewSection"><div class="section-head"><h3>Neighborhood counts</h3><select id="metricSelect" class="control metric-select" aria-label="Map neighborhood counts by"><option value="parks">Park properties</option><option value="schools">School locations</option></select></div><div id="rankList" class="rank-list" aria-label="Neighborhoods ranked by selected count"></div><p class="tiny-note">Counts are source records, not rates or measures of access. Select a row or map area to zoom in.</p></div>
  <div class="section" id="detailSection" hidden><div class="section-head"><h3 id="detailHeading">In this neighborhood</h3><span id="detailCount" class="tiny-note"></span></div><div class="layer-row"><label><input type="checkbox" id="parksToggle" checked> Park properties</label><label><input type="checkbox" id="schoolsToggle" checked> School locations</label></div><div id="entityList" class="entity-list" aria-label="Neighborhood park and school features"></div><p class="tiny-note">The list is a keyboard-accessible alternative to selecting map symbols.</p></div>
  <div class="caveat"><strong>Read the park layer carefully.</strong> It maps NYC Parks property/acquisition records; the source explicitly says public accessibility is not certified. A property record is not necessarily a distinct park or an open-to-public site.</div>
  <p class="source">Inputs: provided park-property, Brooklyn NTA 2020, and Brooklyn school GeoPackages. Park footprints are assigned once to the NTA with the largest area overlap; school points are assigned to their containing NTA. Detailed park geometry is clipped to that NTA for display. GeoPackage table timestamps: 12 Nov 2026 (package metadata, not confirmed observation dates). Source CRS EPSG:4326; area-based assignment in EPSG:2263.</p>
</aside>
<section class="map-shell" aria-label="Interactive Brooklyn map">
  <div class="map-top"><div class="map-title"><strong id="mapTitle">Brooklyn overview</strong><span id="mapSubtitle">Neighborhoods shaded by park-property record count</span></div><div class="map-chip" id="mapCount">69 neighborhoods</div></div>
  <div id="map" role="application" aria-label="Map of Brooklyn neighborhoods, park property footprints, and school locations"></div>
  <div class="legend" id="legend" aria-label="Map legend"></div>
  <div class="map-error" id="mapError" hidden><div><strong>Map library could not load.</strong><p>This explorer needs an internet connection for its map library and basemap. Reopen it while connected; the feature data is embedded in this file.</p></div></div>
</section>
</main>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" integrity="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=" crossorigin=""></script>
<script>
const DATA=__DATA__;
(function(){
 if(!window.L){document.getElementById('mapError').hidden=false;return;}
 const ntaFeatures=DATA.ntas.features, parkFeatures=DATA.parks.features, schoolFeatures=DATA.schools.features;
 const byCode=Object.fromEntries(ntaFeatures.map(f=>[f.properties.code,f]));
 const pByNta={},sByNta={};
 parkFeatures.forEach(f=>(pByNta[f.properties.nta_code]??=[]).push(f));
 schoolFeatures.forEach(f=>(sByNta[f.properties.nta_code]??=[]).push(f));
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const map=L.map('map',{zoomControl:true,preferCanvas:true}).setView([40.66,-73.95],10.6);
 L.tileLayer('https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png',{subdomains:'abcd',maxZoom:20,attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> &copy; <a href="https://carto.com/attributions">CARTO</a>'}).addTo(map);
 const palette=['#eef3e9','#cddfca','#94bd9d','#5b9877','#2e7258'];
 let metric='parks', selected=null, overviewLayer=null, detailParks=null, detailSchools=null, outlineLayer=null;
 const parkLayerById={},schoolLayerById={};
 const select=document.getElementById('neighborhoodSelect');
 const rankList=document.getElementById('rankList');
 ntaFeatures.slice().sort((a,b)=>a.properties.name.localeCompare(b.properties.name)).forEach(f=>{let o=document.createElement('option');o.value=f.properties.code;o.textContent=f.properties.name;select.appendChild(o);});
 function count(f,key=metric){return f.properties[key]||0;}
 function getColor(v,key=metric){let bins=key==='parks'?[0,5,10,20]:[0,10,20,30];if(v===0)return palette[0];if(v<=bins[1])return palette[1];if(v<=bins[2])return palette[2];if(v<=bins[3])return palette[3];return palette[4];}
 function legend(){let title=metric==='parks'?'Park-property records':'School locations';let labels=metric==='parks'?['0','1–5','6–10','11–20','21+']:['0','1–10','11–20','21–30','31+'];document.getElementById('legend').innerHTML='<div class="legend-title">'+title+' by neighborhood</div>'+labels.map((x,i)=>'<div class="legend-row"><span class="swatch" style="background:'+palette[i]+'"></span>'+x+'</div>').join('')+'<div class="legend-row" style="margin-top:8px"><span class="swatch" style="background:#2f8a5f"></span>Park footprint</div><div class="legend-row"><span style="display:inline-block;width:11px;height:11px;border-radius:50%;background:#cf633d;margin:0 1px"></span>School point</div>';}
 function baseStyle(f){return {color:'#6e8778',weight:1,opacity:.82,fillColor:getColor(count(f)),fillOpacity:.78};}
 function bindNta(layer,f){const p=f.properties;layer.bindTooltip(esc(p.name)+' · '+count(f)+' '+(metric==='parks'?'properties':'schools'),{sticky:true});layer.on('click',()=>openNeighborhood(p.code,true));}
 function renderOverview(){if(overviewLayer)map.removeLayer(overviewLayer);if(detailParks)map.removeLayer(detailParks);if(detailSchools)map.removeLayer(detailSchools);if(outlineLayer)map.removeLayer(outlineLayer);selected=null;select.value='';
   overviewLayer=L.geoJSON(DATA.ntas,{style:baseStyle,onEachFeature:bindNta}).addTo(map);
   document.getElementById('overviewSection').hidden=false;document.getElementById('detailSection').hidden=true;
   document.getElementById('modeLabel').textContent='Brooklyn overview';document.getElementById('sideTitle').textContent='Find green space. Find schools.';document.getElementById('sideIntro').textContent='Compare park-property records and school locations across Brooklyn neighborhoods, then open a neighborhood for mapped details.';
   document.getElementById('mapTitle').textContent='Brooklyn overview';document.getElementById('mapSubtitle').textContent='Neighborhoods shaded by '+(metric==='parks'?'park-property record':'school location')+' count';document.getElementById('mapCount').textContent='69 neighborhoods';
   rankList.replaceChildren();let sorted=ntaFeatures.slice().sort((a,b)=>count(b)-count(a)||a.properties.name.localeCompare(b.properties.name));sorted.forEach((f,i)=>{let p=f.properties,b=document.createElement('button');b.className='rank-item';b.type='button';b.innerHTML='<span class="rank-no">'+(i+1)+'</span><span class="rank-copy"><strong>'+esc(p.name)+'</strong><span>'+esc(p.code)+'</span></span><span class="rank-value">'+count(f)+'</span>';b.addEventListener('click',()=>openNeighborhood(p.code,true));rankList.appendChild(b);});
   legend();document.getElementById('parksToggle').checked=true;document.getElementById('schoolsToggle').checked=true;
 }
 function popupPark(p){return '<div class="popup-title">'+esc(p.name)+'</div><div class="popup-meta">'+esc(p.type)+'</div>'+(p.address?'<div class="popup-meta">'+esc(p.address)+'</div>':'')+(p.location?'<div class="popup-meta">'+esc(p.location)+'</div>':'')+(p.acres!==null?'<div class="popup-meta">Source acreage: '+esc(p.acres)+'</div>':'')+'<div class="popup-tag">Property record · access not certified</div>';}
 function popupSchool(p){return '<div class="popup-title">'+esc(p.name)+'</div><div class="popup-meta">ATS: '+esc(p.ats)+(p.building?' · Building: '+esc(p.building):'')+'</div><div class="popup-tag">School location record</div>';}
 function openNeighborhood(code,zoom){const f=byCode[code];if(!f)return;selected=code;select.value=code;if(overviewLayer){map.removeLayer(overviewLayer);overviewLayer=null;}if(detailParks){map.removeLayer(detailParks);detailParks=null;}if(detailSchools){map.removeLayer(detailSchools);detailSchools=null;}if(outlineLayer)map.removeLayer(outlineLayer);
   outlineLayer=L.geoJSON(f,{style:{color:'#285f49',weight:2.5,opacity:1,fillColor:'#92b998',fillOpacity:.12},interactive:false}).addTo(map);
   document.getElementById('overviewSection').hidden=true;document.getElementById('detailSection').hidden=false;
   document.getElementById('modeLabel').textContent='Neighborhood view';document.getElementById('sideTitle').textContent=f.properties.name;document.getElementById('sideIntro').textContent='Explore park-property footprints and school location records inside this neighborhood boundary.';
   document.getElementById('detailHeading').textContent=f.properties.name;document.getElementById('detailCount').textContent=f.properties.parks+' properties · '+f.properties.schools+' schools';
   document.getElementById('mapTitle').textContent=f.properties.name;document.getElementById('mapSubtitle').textContent='Detailed records clipped to this neighborhood boundary';document.getElementById('mapCount').textContent=f.properties.parks+' properties · '+f.properties.schools+' schools';
   const pfs=pByNta[code]||[],sfs=sByNta[code]||[];Object.keys(parkLayerById).forEach(k=>delete parkLayerById[k]);Object.keys(schoolLayerById).forEach(k=>delete schoolLayerById[k]);
   detailParks=L.geoJSON({type:'FeatureCollection',features:pfs},{style:{color:'#236748',weight:1.15,fillColor:'#3d9669',fillOpacity:.73},onEachFeature:(feat,layer)=>{const p=feat.properties;layer.bindPopup(popupPark(p));layer.bindTooltip(esc(p.name),{sticky:true});parkLayerById[p.uid]=layer;}});
   detailSchools=L.geoJSON({type:'FeatureCollection',features:sfs},{pointToLayer:(feat,latlng)=>L.circleMarker(latlng,{radius:6,weight:1.5,color:'#fff',fillColor:'#cf633d',fillOpacity:1}),onEachFeature:(feat,layer)=>{const p=feat.properties;layer.bindPopup(popupSchool(p));layer.bindTooltip(esc(p.name),{sticky:true});schoolLayerById[p.uid]=layer;}});
   if(document.getElementById('parksToggle').checked)detailParks.addTo(map);if(document.getElementById('schoolsToggle').checked)detailSchools.addTo(map);
   renderEntityList(pfs,sfs);
   if(zoom){map.fitBounds(L.geoJSON(f).getBounds(),{padding:[40,40],maxZoom:15});}
 }
 function renderEntityList(pfs,sfs){const list=document.getElementById('entityList');list.replaceChildren();const items=[...pfs.map(f=>({type:'park',feature:f})),...sfs.map(f=>({type:'school',feature:f}))].sort((a,b)=>a.feature.properties.name.localeCompare(b.feature.properties.name));if(!items.length){list.innerHTML='<div class="empty">No records allocated to this neighborhood.</div>';return;}items.forEach(({type,feature})=>{const p=feature.properties,b=document.createElement('button');b.type='button';b.className='entity-item '+(type==='school'?'school':'');b.innerHTML='<span class="dot" aria-hidden="true"></span><span class="entity-copy"><strong>'+esc(p.name)+'</strong><span>'+(type==='school'?'School location · '+esc(p.ats):esc(p.type)+(p.address?' · '+esc(p.address):''))+'</span></span>';b.addEventListener('click',()=>focusFeature(type,p.uid));list.appendChild(b);});}
 function focusFeature(type,id){const featureList=type==='school'?schoolFeatures:parkFeatures;const feat=featureList.find(f=>f.properties.uid===id);if(!feat)return;const code=feat.properties.nta_code;openNeighborhood(code,true);const layer=(type==='school'?schoolLayerById:parkLayerById)[id];if(!layer)return;setTimeout(()=>{if(type==='school'){const ll=layer.getLatLng();map.setView(ll,17,{animate:true});}else{const bounds=layer.getBounds?.();if(bounds&&bounds.isValid())map.fitBounds(bounds,{padding:[65,65],maxZoom:17});}layer.openPopup();},220);}
 document.getElementById('metricSelect').addEventListener('change',e=>{metric=e.target.value;renderOverview();});
 select.addEventListener('change',e=>{if(e.target.value)openNeighborhood(e.target.value,true);else{renderOverview();map.fitBounds(overviewBounds,{padding:[28,28]});}});
 document.getElementById('overviewBtn').addEventListener('click',()=>{renderOverview();map.fitBounds(overviewBounds,{padding:[28,28]});});
 document.getElementById('parksToggle').addEventListener('change',e=>{if(!detailParks)return;if(e.target.checked)detailParks.addTo(map);else map.removeLayer(detailParks);});
 document.getElementById('schoolsToggle').addEventListener('change',e=>{if(!detailSchools)return;if(e.target.checked)detailSchools.addTo(map);else map.removeLayer(detailSchools);});
 const searchInput=document.getElementById('searchInput'),results=document.getElementById('searchResults');
 function searchItems(q){let norm=q.trim().toLocaleLowerCase();if(norm.length<2){results.classList.remove('open');searchInput.setAttribute('aria-expanded','false');return;}let matches=[];for(const f of parkFeatures){const p=f.properties,hay=(p.name+' '+p.address+' '+p.location+' '+p.type).toLocaleLowerCase();if(hay.includes(norm))matches.push({type:'park',f});}for(const f of schoolFeatures){const p=f.properties,hay=(p.name+' '+p.ats+' '+p.building).toLocaleLowerCase();if(hay.includes(norm))matches.push({type:'school',f});}matches.sort((a,b)=>a.f.properties.name.localeCompare(b.f.properties.name));results.replaceChildren();if(!matches.length){results.innerHTML='<div class="empty">No matching features found.</div>';}else matches.slice(0,12).forEach(({type,f})=>{const p=f.properties,b=document.createElement('button');b.type='button';b.className='search-result';b.setAttribute('role','option');b.innerHTML='<strong>'+esc(p.name)+'</strong><span>'+(type==='school'?'School · '+esc(p.ats):'Park property · '+esc(p.nta_name))+'</span>';b.addEventListener('click',()=>{results.classList.remove('open');searchInput.setAttribute('aria-expanded','false');searchInput.value=p.name;focusFeature(type,p.uid);});results.appendChild(b);});results.classList.add('open');searchInput.setAttribute('aria-expanded','true');}
 searchInput.addEventListener('input',e=>searchItems(e.target.value));searchInput.addEventListener('keydown',e=>{if(e.key==='Escape'){results.classList.remove('open');searchInput.setAttribute('aria-expanded','false');}if(e.key==='Enter'){let first=results.querySelector('button');if(first){e.preventDefault();first.click();}}});document.addEventListener('click',e=>{if(!e.target.closest('.search-wrap')){results.classList.remove('open');searchInput.setAttribute('aria-expanded','false');}});
 const overviewBounds=L.geoJSON(DATA.ntas).getBounds();renderOverview();map.fitBounds(overviewBounds,{padding:[28,28]});setTimeout(()=>map.invalidateSize(),100);
})();
</script>
</body>
</html>'''.replace('__DATA__',encoded)
out=workspace/'brooklyn_park_school_explorer.html'
out.write_text(html_doc,encoding='utf-8')
readme='''# Brooklyn parks + schools explorer\n\n## Run locally\n\n1. Keep `brooklyn_park_school_explorer.html` as a standalone file.\n2. Serve this folder over HTTP (recommended): `python -m http.server 8000`\n3. Open `http://localhost:8000/brooklyn_park_school_explorer.html`.\n\nThe feature data is embedded in the HTML. Leaflet and the CARTO/OpenStreetMap basemap are loaded from public services, so an internet connection is required for the map. No credentials are needed.\n\n## What it shows\n\n- Brooklyn-wide overview: 69 Brooklyn 2020 Neighborhood Tabulation Areas shaded by source-record counts; switch between park-property records and school location records. Select a neighborhood from the map, rank list, or dropdown.\n- Neighborhood view: detailed park-property polygon records and school point records, independently switchable; search and an accessible feature list support locating records without map clicking.\n- Park features are clipped at the assigned neighborhood boundary in this display. This is a cartographic representation only.\n\n## Data and interpretation\n\nInputs are the provided `park_property_footprints_nyc.gpkg`, `nta_brooklyn.gpkg`, and `schools_brooklyn.gpkg`. Input layers are EPSG:4326. Brooklyn parks were selected by `borough = B`: 628 polygon records, all marked `retired=False`. The source's `park_data_semantics` field says these are NYC Parks property/acquisition records and that public accessibility is not certified. Thus the map does not establish public access, and property-record counts are not unique-park counts. The 600 school points have 600 distinct ATS identifiers.\n\nFor assigning each park polygon to one neighborhood, source and NTA geometries were transformed to EPSG:2263 (New York Long Island State Plane, feet), and the park was allocated to the NTA with the greatest polygon-intersection area. Each school point was assigned to its containing NTA. Neighborhood metrics are counts of those assigned source records; they are not rates, population-normalized measures, proximity analyses, service areas, or evidence of access/equity.\n\nThe GeoPackage table metadata timestamps are 2026-11-12. They may reflect packaging/update time, not the date observations were collected; source-vintage dates and upstream source URLs were not supplied. NTA boundaries and detailed map geometries are lightly simplified for display, park geometries are clipped to their assigned NTA, and source feature counts/attributes are retained. GeoJSON coordinates remain WGS84 longitude/latitude; Leaflet displays them over a Web Mercator tile basemap.\n\n## Validation performed\n\n- Checked source CRSs, geometry types/extents, feature counts, and geometry validity.\n- Confirmed 628 Brooklyn park records, 600 school points with unique ATS values, and 69 unique neighborhood polygons.\n- Verified every park is assigned once and every school point is assigned once; neighborhood park counts sum to 628 and school counts sum to 600.\n- Checked generated feature collections and coordinate ranges and confirmed embedded JSON parses.\n\nThis is a static local explorer, not an authoritative service or a substitute for current agency records. Basemap/service availability, accessibility with assistive technology, and performance across target devices have not been user-tested.\n'''
(workspace/'README_brooklyn_park_school_explorer.md').write_text(readme,encoding='utf-8')
print('output',out,'bytes',out.stat().st_size)
print('assigned park counts',sum(p_counts.values()),'school counts',sum(s_counts.values()),'NTA',len(nta_features))
print('school max',max(s_counts.values()),'park max',max(p_counts.values()),'min parks',min(p_counts.get(str(x),0) for x in ntas.nta2020),'min schools',min(s_counts.get(str(x),0) for x in ntas.nta2020))
print('geojson bytes',len(encoded),'park records',len(park_features),'school records',len(school_features))