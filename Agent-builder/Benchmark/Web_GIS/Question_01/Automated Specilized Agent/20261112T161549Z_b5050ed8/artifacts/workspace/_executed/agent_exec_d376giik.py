from pathlib import Path
import os, textwrap, json
W=Path(os.environ['AGENT_WORKSPACE'])/'brooklyn_explorer'
html=r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Brooklyn Parks & Public Schools Explorer</title>
<style>
:root{--ink:#172d36;--muted:#5a7078;--line:#d8e1e1;--panel:#fff;--paper:#f3f6f4;--green:#2c7454;--orange:#c75d2c;--blue:#dce9e8}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif}
header{padding:16px 22px 13px;background:#173b3d;color:#f5faf7;border-bottom:4px solid #84b895}
header h1{font-size:1.35rem;margin:0 0 3px;letter-spacing:.01em}header p{margin:0;color:#d4e6df;font-size:.91rem}
.shell{height:calc(100vh - 82px);min-height:560px;display:grid;grid-template-columns:minmax(310px,370px) 1fr;gap:12px;padding:12px}
aside{background:var(--panel);border:1px solid var(--line);border-radius:10px;display:flex;flex-direction:column;min-height:0;overflow:hidden}
.controls{padding:14px;border-bottom:1px solid var(--line)}.totals{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:12px}.stat{background:#f2f7f4;border:1px solid #e3ebe6;border-radius:8px;padding:8px 10px}.stat strong{display:block;font-size:1.16rem;color:#225945}.stat span{display:block;color:var(--muted);font-size:.76rem;line-height:1.2}
label{display:block;font-size:.81rem;font-weight:650;margin:9px 0 4px}input[type=search],select{width:100%;padding:9px 10px;border:1px solid #bdccca;border-radius:6px;background:white;color:var(--ink);font:inherit}input:focus,select:focus,button:focus-visible{outline:3px solid #83c9ad;outline-offset:1px}
.filterrow{display:grid;grid-template-columns:1fr 1fr;gap:10px}.toggles{display:flex;gap:17px;flex-wrap:wrap;margin-top:10px}.toggles label{display:flex;align-items:center;gap:6px;margin:0;font-weight:550}.toggles input{accent-color:var(--green)}
#resultSummary{font-size:.81rem;color:var(--muted);padding:9px 14px 5px}.results{overflow:auto;min-height:90px;flex:1;padding:0 9px 10px}.result{display:block;width:100%;text-align:left;background:#fff;border:0;border-bottom:1px solid #edf1ef;padding:9px 7px;border-radius:5px;color:var(--ink);cursor:pointer}.result:hover,.result[aria-current=true]{background:#edf6f1}.result strong{display:block;font-size:.88rem;line-height:1.28}.result small{display:block;color:var(--muted);margin-top:2px}.kind{display:inline-block;border-radius:20px;font-size:.67rem;font-weight:700;padding:1px 6px;margin-right:5px;vertical-align:1px}.kind.park{background:#e0f0e5;color:#245e3c}.kind.school{background:#fff0e8;color:#9c4825}
.detail{border-top:1px solid var(--line);padding:12px 14px;max-height:34%;overflow:auto;background:#fbfcfb}.detail h2{font-size:1rem;margin:0 0 8px}.detail dl{display:grid;grid-template-columns:110px 1fr;gap:5px 9px;margin:0;font-size:.82rem}.detail dt{color:var(--muted)}.detail dd{margin:0;overflow-wrap:anywhere}.empty{color:var(--muted);font-size:.85rem}
main{min-width:0;display:flex;flex-direction:column;background:white;border:1px solid var(--line);border-radius:10px;overflow:hidden}.mapbar{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:9px 13px;border-bottom:1px solid var(--line)}.mapbar strong{font-size:.9rem}.mapbar small{color:var(--muted)}.mapbuttons{display:flex;gap:6px}.mapbuttons button{border:1px solid #bdccca;background:white;border-radius:6px;color:var(--ink);font:inherit;padding:5px 10px;cursor:pointer}.mapbuttons button:hover{background:#eef5f1}
.mapwrap{flex:1;min-height:0;position:relative;background:#eaf0ef}#map{display:block;width:100%;height:100%;touch-action:none;cursor:grab}#map.dragging{cursor:grabbing}.mapbg{fill:#eaf0ef}.nta{fill:#f8faf7;stroke:#8da6a1;stroke-width:1;vector-effect:non-scaling-stroke}.park-shape{fill:#66a979;fill-opacity:.67;stroke:#226442;stroke-width:1.15;vector-effect:non-scaling-stroke;cursor:pointer}.park-shape:hover,.park-shape.selected{fill:#2c8555;fill-opacity:.92;stroke:#143e2c;stroke-width:2.5}.school-dot{fill:#df7644;stroke:#fff;stroke-width:1.6;vector-effect:non-scaling-stroke;cursor:pointer}.school-dot:hover,.school-dot.selected{fill:#a43e14;stroke:#39231b;stroke-width:2.3}.north{font:700 13px system-ui;fill:#405d5b}.legend{position:absolute;left:12px;bottom:12px;background:#ffffffed;border:1px solid #ced8d6;border-radius:7px;padding:8px 10px;font-size:.77rem;box-shadow:0 1px 5px #18352b18}.legrow{display:flex;align-items:center;gap:7px;margin:3px 0}.swatch{width:14px;height:11px;border:1px solid #777}.swatch.park{background:#66a979;border-color:#226442}.swatch.school{width:10px;height:10px;border-radius:50%;background:#df7644;border-color:white;box-shadow:0 0 0 1px #a65432}.swatch.nta{background:#f8faf7;border-color:#8da6a1}
.notice{font-size:.75rem;color:#546b71;padding:8px 12px;border-top:1px solid var(--line);background:#fbfcfb}.loading{padding:24px;color:var(--muted)}
@media(max-width:850px){.shell{height:auto;min-height:calc(100vh - 82px);grid-template-columns:1fr;padding:8px}.mapwrap{height:55vh;min-height:360px;flex:none}aside{min-height:510px}.detail{max-height:none}.results{max-height:340px;flex:none}main{grid-row:1}header{padding-left:14px}}
@media(max-width:430px){header h1{font-size:1.1rem}.filterrow{grid-template-columns:1fr}.shell{gap:8px}.mapbar{align-items:flex-start}.mapbar small{display:block}.mapbuttons button{padding:5px 8px}}
</style>
</head>
<body>
<header><h1>Brooklyn Parks &amp; Public Schools</h1><p>A local feature explorer: park-property footprints, public-school location points, and neighborhood outlines.</p></header>
<div class="shell">
<aside aria-label="Search and feature information">
  <section class="controls">
    <div class="totals"><div class="stat"><strong>628</strong><span>Brooklyn park-property records</span></div><div class="stat"><strong>600</strong><span>public-school location records</span></div></div>
    <label for="search">Search name, address, ID, type, or ZIP</label><input id="search" type="search" placeholder="e.g. Prospect Park, 11215, P.S. 3" autocomplete="off">
    <div class="filterrow"><div><label for="parkType">Park category</label><select id="parkType"><option value="">All categories</option></select></div><div><label for="district">School district</label><select id="district"><option value="">All districts</option></select></div></div>
    <div class="toggles"><label><input id="showParks" type="checkbox" checked> Parks</label><label><input id="showSchools" type="checkbox" checked> Schools</label><label><input id="showNta" type="checkbox" checked> Neighborhood outlines</label></div>
  </section>
  <div id="resultSummary" aria-live="polite">Loading local data…</div><div class="results" id="results" aria-label="Matching features"></div>
  <section class="detail" id="details" aria-live="polite"><div class="empty">Select a park or school on the map or in the results list to inspect its attributes.</div></section>
</aside>
<main aria-label="Brooklyn geographic map">
  <div class="mapbar"><div><strong>Brooklyn feature map</strong><small> · Pan by dragging; zoom with wheel, buttons, or trackpad.</small></div><div class="mapbuttons"><button id="zoomIn" type="button" aria-label="Zoom in">＋</button><button id="zoomOut" type="button" aria-label="Zoom out">−</button><button id="fit" type="button">Fit Brooklyn</button></div></div>
  <div class="mapwrap"><svg id="map" viewBox="0 0 1000 760" role="img" aria-label="Map of Brooklyn park properties and public school locations"><rect class="mapbg" x="0" y="0" width="1000" height="760"/><g id="viewport"><g id="ntaLayer"></g><g id="parkLayer"></g><g id="schoolLayer"></g></g><g aria-hidden="true"><text class="north" x="954" y="42">N</text><path d="M960 50 L960 77 M955 58 L960 50 L965 58" fill="none" stroke="#405d5b" stroke-width="2"/></g></svg>
    <div class="legend" aria-label="Map legend"><div class="legrow"><span class="swatch park"></span> NYC Parks property footprint</div><div class="legrow"><span class="swatch school"></span> Public-school location</div><div class="legrow"><span class="swatch nta"></span> Neighborhood outline</div></div>
  </div>
  <div class="notice">Local geometry shown in Web Mercator for display only; this map is not a street map and does not support distance or area measurement. Source record dates are not supplied.</div>
</main>
</div>
<script>
(()=>{
'use strict';
const R=6378137, W=1000,H=760,PAD=34;
const map=document.getElementById('map'), vp=document.getElementById('viewport');
const els={search:document.getElementById('search'),parkType:document.getElementById('parkType'),district:document.getElementById('district'),showParks:document.getElementById('showParks'),showSchools:document.getElementById('showSchools'),showNta:document.getElementById('showNta'),summary:document.getElementById('resultSummary'),results:document.getElementById('results'),details:document.getElementById('details'),parks:document.getElementById('parkLayer'),schools:document.getElementById('schoolLayer'),nta:document.getElementById('ntaLayer')};
let parks=[],schools=[],ntas=[],screenFn,tx=0,ty=0,zoom=1,drag=null,selected=null,drawn={parks:[],schools:[]};
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const nice=s=>s==null||s===''?'Not recorded':String(s);
function merc(lon,lat){let cl=Math.max(-85.0511,Math.min(85.0511,lat));return [R*lon*Math.PI/180,R*Math.log(Math.tan(Math.PI/4+cl*Math.PI/360))]}
function coordinateBounds(collections){let b=[Infinity,Infinity,-Infinity,-Infinity];function walk(c){if(typeof c[0]==='number'){let q=merc(c[0],c[1]);b[0]=Math.min(b[0],q[0]);b[1]=Math.min(b[1],q[1]);b[2]=Math.max(b[2],q[0]);b[3]=Math.max(b[3],q[1]);}else c.forEach(walk)}collections.forEach(fc=>fc.features.forEach(f=>walk(f.geometry.coordinates)));return b}
function geometryCoords(g,fn){if(g.type==='Point')return fn(g.coordinates);function ringPath(r){return r.map((c,i)=>{let p=fn(c);return (i?'L':'M')+p[0].toFixed(2)+' '+p[1].toFixed(2)}).join(' ')+' Z'}if(g.type==='Polygon')return g.coordinates.map(ringPath).join(' ');if(g.type==='MultiPolygon')return g.coordinates.flatMap(poly=>poly.map(ringPath)).join(' ');return ''}
function applyView(){vp.setAttribute('transform',`translate(${tx} ${ty}) scale(${zoom})`)}
function resetView(){tx=0;ty=0;zoom=1;applyView()}
function xyForGeometry(g){return geometryCoords(g,screenFn)}
function featureLabel(k,i){let f=(k==='parks'?parks:schools)[i];return f?.properties?.name||'Unnamed feature'}
function titlePopup(k,f){let p=f.properties||{};if(k==='parks')return `<strong>${esc(p.name)}</strong><br>${esc(p.category||'Park property')}${p.acres!=null?' · '+esc(p.acres)+' acres':''}<br>${esc(p.address||'Address not recorded')}`;return `<strong>${esc(p.name)}</strong><br>Public-school location · District ${esc(p.district)}<br>ATS ${esc(p.ats_id)}`}
function makeNode(tag,attrs={}){let el=document.createElementNS('http://www.w3.org/2000/svg',tag);for(const [k,v] of Object.entries(attrs))el.setAttribute(k,v);return el}
function renderBoundaries(){els.nta.replaceChildren();if(!els.showNta.checked)return;ntas.forEach((f)=>{let d=xyForGeometry(f.geometry);let node=makeNode('path',{d,class:'nta','aria-hidden':'true'});els.nta.appendChild(node)})}
function currentFeatures(){let q=els.search.value.trim().toLocaleLowerCase();let typ=els.parkType.value,dist=els.district.value;let arr=[];
 if(els.showParks.checked) parks.forEach((f,i)=>{let p=f.properties||{};if(typ&&p.category!==typ)return;if(q&&!JSON.stringify(p).toLocaleLowerCase().includes(q))return;arr.push({kind:'parks',i,f})});
 if(els.showSchools.checked) schools.forEach((f,i)=>{let p=f.properties||{};if(dist&&String(p.district)!==dist)return;if(q&&!JSON.stringify(p).toLocaleLowerCase().includes(q))return;arr.push({kind:'schools',i,f})});
 return arr.sort((a,b)=>String(a.f.properties.name||'').localeCompare(String(b.f.properties.name||''),'en'));
}
function selectFeature(kind,i,zoomTo=false){selected={kind,i};renderLayers();renderResults();renderDetails();if(zoomTo){let f=(kind==='parks'?parks:schools)[i],coords=geometryCoords(f.geometry,screenFn);let xs=[],ys=[];if(kind==='schools'){xs=[coords[0]];ys=[coords[1]]}else{let matches=coords.match(/[-\d.]+/g)||[];for(let j=0;j+1<matches.length;j+=2){xs.push(+matches[j]);ys.push(+matches[j+1])}}if(xs.length){let cx=(Math.min(...xs)+Math.max(...xs))/2,cy=(Math.min(...ys)+Math.max(...ys))/2;zoom=Math.min(3.2,Math.max(1.7,zoom));tx=W/2-zoom*cx;ty=H/2-zoom*cy;applyView()}}}
function renderLayers(){els.parks.replaceChildren();els.schools.replaceChildren();drawn={parks:[],schools:[]};const arr=currentFeatures();for(const item of arr){let {kind,i,f}=item,p=f.properties||{}, isSel=selected?.kind===kind&&selected.i===i;let node;
 if(kind==='parks'){node=makeNode('path',{d:xyForGeometry(f.geometry),class:'park-shape'+(isSel?' selected':''),tabindex:'0',role:'button','aria-label':`Park property: ${p.name||'unnamed'}`, 'data-kind':kind,'data-index':i});}
 else {let xy=xyForGeometry(f.geometry);node=makeNode('circle',{cx:xy[0],cy:xy[1],r:'5.4',class:'school-dot'+(isSel?' selected':''),tabindex:'0',role:'button','aria-label':`School location: ${p.name||'unnamed'}, district ${p.district}`, 'data-kind':kind,'data-index':i});}
 let title=makeNode('title');title.textContent=(kind==='parks'?`${p.name||'Park property'} — ${p.category||'Category not recorded'}`:`${p.name||'School'} — District ${p.district}`);node.appendChild(title);(kind==='parks'?els.parks:els.schools).appendChild(node);drawn[kind].push(i);
 }}
function detailsRows(kind,p){if(kind==='parks')return [['Record type','NYC Parks property footprint'],['Category',nice(p.category)],['Subtype',nice(p.subtype)],['Recorded area',p.acres==null?'Not recorded':`${p.acres} acres`],['Address',nice(p.address)],['ZIP code',nice(p.zipcode)],['Jurisdiction',nice(p.jurisdiction)],['Acquisition date',nice(p.acquired)],['Property ID',nice(p.property_id)]];
 let lon=p.longitude,lat=p.latitude;return [['Record type','Public-school location'],['ATS identifier',nice(p.ats_id)],['Building code',nice(p.building_code)],['Location code',nice(p.location_code)],['Geographic district',nice(p.district)],['Coordinates',`${Number(lat).toFixed(5)}° N, ${Math.abs(Number(lon)).toFixed(5)}° W`]]}
function renderDetails(){if(!selected){els.details.innerHTML='<div class="empty">Select a park or school on the map or in the results list to inspect its attributes.</div>';return}let kind=selected.kind,p=(kind==='parks'?parks:schools)[selected.i].properties||{};let h=document.createElement('div'),title=document.createElement('h2');title.textContent=p.name||'Unnamed feature';h.appendChild(title);let dl=document.createElement('dl');for(let [label,value] of detailsRows(kind,p)){let dt=document.createElement('dt'),dd=document.createElement('dd');dt.textContent=label;dd.textContent=value;dl.append(dt,dd)}h.appendChild(dl);if(kind==='parks'){let note=document.createElement('p');note.className='empty';note.textContent='Property/acquisition inventory; the record does not certify public access or current amenities.';h.appendChild(note)}else{let note=document.createElement('p');note.className='empty';note.textContent='Location and identifier data only; grade levels, enrollment, and operating status are not included here.';h.appendChild(note)}els.details.replaceChildren(h)}
function renderResults(){let arr=currentFeatures();els.summary.textContent=`${arr.length.toLocaleString()} matching feature${arr.length===1?'':'s'}${arr.length>100?' · first 100 shown':''}`;els.results.replaceChildren();if(!arr.length){let d=document.createElement('div');d.className='empty';d.style.padding='10px';d.textContent='No matching records. Try a broader search or turn on a layer.';els.results.appendChild(d);return}
 for(const {kind,i,f} of arr.slice(0,100)){let p=f.properties||{},b=document.createElement('button');b.type='button';b.className='result';b.setAttribute('aria-current',String(selected?.kind===kind&&selected.i===i));let extra=kind==='parks'?`${p.category||'Park property'}${p.acres!=null?' · '+p.acres+' acres':''}${p.address?' · '+p.address:''}`:`District ${p.district} · ATS ${p.ats_id}`;b.innerHTML=`<strong><span class="kind ${kind==='parks'?'park':'school'}">${kind==='parks'?'PARK':'SCHOOL'}</span>${esc(p.name||'Unnamed feature')}</strong><small>${esc(extra)}</small>`;b.addEventListener('click',()=>selectFeature(kind,i,true));els.results.appendChild(b)} }
function bindMap(){map.addEventListener('click',e=>{let n=e.target.closest('[data-kind]');if(n)selectFeature(n.dataset.kind,+n.dataset.index,false)});map.addEventListener('keydown',e=>{if((e.key==='Enter'||e.key===' ')&&e.target.matches('[data-kind]')){e.preventDefault();selectFeature(e.target.dataset.kind,+e.target.dataset.index,false)}});
 map.addEventListener('pointerdown',e=>{if(e.target.closest('[data-kind]'))return;drag={x:e.clientX,y:e.clientY,tx,ty};map.classList.add('dragging');map.setPointerCapture(e.pointerId)});map.addEventListener('pointermove',e=>{if(!drag)return;let b=map.getBoundingClientRect();tx=drag.tx+(e.clientX-drag.x)*W/b.width;ty=drag.ty+(e.clientY-drag.y)*H/b.height;applyView()});function end(){drag=null;map.classList.remove('dragging')}map.addEventListener('pointerup',end);map.addEventListener('pointercancel',end);
 map.addEventListener('wheel',e=>{e.preventDefault();let r=map.getBoundingClientRect(),px=(e.clientX-r.left)*W/r.width,py=(e.clientY-r.top)*H/r.height,old=zoom;zoom=Math.max(.75,Math.min(8,zoom*(e.deltaY<0?1.15:1/1.15)));tx=px-(px-tx)*zoom/old;ty=py-(py-ty)*zoom/old;applyView()},{passive:false});
}
function refresh(){renderBoundaries();if(selected){let list=selected.kind==='parks'?parks:schools;if(!list[selected.i])selected=null;else{let p=list[selected.i].properties;if(selected.kind==='parks'&&((els.parkType.value&&p.category!==els.parkType.value)||!els.showParks.checked))selected=null;if(selected?.kind==='schools'&&((els.district.value&&String(p.district)!==els.district.value)||!els.showSchools.checked))selected=null}}renderLayers();renderResults();renderDetails()}
async function init(){try{let [pa,sc,na]=await Promise.all(['parks.geojson','schools.geojson','neighborhoods.geojson'].map(x=>fetch(x).then(r=>{if(!r.ok)throw Error(`Could not load ${x} (${r.status})`);return r.json()})));parks=pa.features;schools=sc.features;ntas=na.features;
 const bounds=coordinateBounds([pa,sc,na]),dx=bounds[2]-bounds[0],dy=bounds[3]-bounds[1],scale=Math.min((W-2*PAD)/dx,(H-2*PAD)/dy),offx=(W-dx*scale)/2,offy=(H-dy*scale)/2;screenFn=c=>{let q=merc(c[0],c[1]);return [offx+(q[0]-bounds[0])*scale,offy+(bounds[3]-q[1])*scale]};
 [...new Set(parks.map(f=>f.properties.category).filter(Boolean))].sort().forEach(v=>els.parkType.add(new Option(v,v)));[...new Set(schools.map(f=>String(f.properties.district).padStart(2,'0')))].sort().forEach(v=>els.district.add(new Option(`District ${Number(v)}`,String(Number(v)))));
 bindMap();['input','change'].forEach(ev=>{els.search.addEventListener(ev,refresh);els.parkType.addEventListener(ev,refresh);els.district.addEventListener(ev,refresh);els.showParks.addEventListener(ev,refresh);els.showSchools.addEventListener(ev,refresh);els.showNta.addEventListener(ev,refresh)});
 document.getElementById('zoomIn').onclick=()=>{zoom=Math.min(8,zoom*1.35);tx=W/2-(W/2-tx)*1.35;ty=H/2-(H/2-ty)*1.35;applyView()};document.getElementById('zoomOut').onclick=()=>{let f=1/1.35;zoom=Math.max(.75,zoom*f);tx=W/2-(W/2-tx)*f;ty=H/2-(H/2-ty)*f;applyView()};document.getElementById('fit').onclick=()=>{selected=null;resetView();refresh()};refresh();
 }catch(e){els.summary.textContent='Data could not be loaded';els.results.innerHTML=`<div class="empty" style="padding:10px">${esc(e.message)}<br>Start the included local server and open the page through <code>http://localhost</code>; browsers block local data fetches from a file URL.</div>`}}
init();
})();
</script>
</body></html>'''
(W/'index.html').write_text(html,encoding='utf-8')
readme='''# Brooklyn Parks & Public Schools Explorer

A static, locally served web map built from the three supplied GeoPackages. All feature data and the map renderer run locally in the browser; no CDN, external map tiles, or API key is used.

## Run

From this folder, run:

```sh
python3 -m http.server 8000
```

Then open <http://localhost:8000/>. A local HTTP server is needed because browsers restrict `fetch()` from `file://`. Stop with Ctrl+C. Python 3 only; no install/build step.

## What is shown

- **628 NYC Parks property-footprint records** selected from `park_property_footprints_nyc.gpkg` where `borough = B` (Brooklyn). Search/filter by recorded name, category, address, ZIP, etc. The map uses property polygons; the inventory does not certify public access, amenities, or current operating status. A feature is a property record, not necessarily a uniquely named destination: names can repeat.
- **600 public-school location records** from `schools_brooklyn.gpkg`, with school name, ATS/building/location identifiers, geographic district, and coordinates. These are location records, not enrollment or student-population data; grades and operating status are not provided.
- **69 Brooklyn neighborhood outlines** from `nta_brooklyn.gpkg`, for geographic context only.

The dataset observation/update dates and authoritative source URLs were not present in the supplied files, so they are marked unknown rather than inferred from file metadata. See `metadata.json` for input filenames, selected attributes, record counts, CRS, and validation notes. Exported GeoJSON keeps feature coordinates in the supplied EPSG:4326; the SVG map transforms them to spherical Web Mercator (EPSG:3857) for display. No distance or area measurements are performed. Park acreage is the supplied attribute, not recalculated from the geometry. A blank address or unrecorded property field is missing, not evidence of absence.

The renderer is a simple local vector canvas with neighborhood boundaries, not a street basemap. Geographic outlines and locations can be explored offline; no browser-side geocoding or routing is included.
'''
(W/'README.md').write_text(readme,encoding='utf-8')
(W/'metadata.json').write_text(json.dumps({
 'title':'Brooklyn parks and public-school local explorer',
 'input_files':['park_property_footprints_nyc.gpkg','schools_brooklyn.gpkg','nta_brooklyn.gpkg'],
 'observation_or_update_dates':'Not supplied/verified in input metadata; unknown.',
 'coordinate_reference_system':'Source and exported GeoJSON: EPSG:4326, longitude/latitude. Display: browser transforms to spherical Web Mercator (EPSG:3857); display only.',
 'feature_definitions':{
  'parks':'628 source records with borough code B, shown as NYC Parks property-footprint polygons; records are property/acquisition inventory, public accessibility not certified.',
  'schools':'600 supplied Brooklyn public-school location points; attributes are school name, ATS/building/location codes, geographic district, and source coordinates.',
  'neighborhoods':'69 supplied Brooklyn Neighborhood Tabulation Area polygon features, used only as context.'},
 'validation':{'source_crs_all':'EPSG:4326','brooklyn_park_records':628,'park_polygon_geometries_valid':628,'school_location_records':600,'school_points_covered_by_union_of_69_nta_features':600,'park_polygons_intersect_nta_union':628,'park_feature_id_unique_count':628,'school_ats_id_unique_count':600},
 'files':{'parks.geojson':628,'schools.geojson':600,'neighborhoods.geojson':69},
 'limitations':['Source dates and original authoritative URLs unavailable in supplied data.','Park property records are not proof of public access or current amenities.','School point records do not provide grades, enrollment, or operating status.','No street basemap; no distance/area calculations; park acreage uses the supplied attribute.','Neighborhood outlines are contextual boundaries, not a statement about current administrative services.']
},indent=2),encoding='utf-8')
(W/'run_local.sh').write_text('#!/bin/sh\ncd "$(dirname "$0")"\nexec python3 -m http.server "${PORT:-8000}"\n',encoding='utf-8')
(W/'run_local.sh').chmod(0o755)
print('created',[(p.name,p.stat().st_size) for p in W.iterdir()])