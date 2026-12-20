import json, os, csv, math, hashlib
from pathlib import Path
from collections import Counter
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
S=json.load(open(D/'web_service_features.geojson')); M=json.load(open(D/'web_map_features.geojson'))
sf=S['features']; mf=M['features']
# Reconciliation validation by ATS (unique in both) and independent web_id cross-check.
s_by={f['properties']['ATS']:f for f in sf}; m_by={f['properties']['ATS']:f for f in mf}
assert len(sf)==120 and len(s_by)==120 and len(mf)==106 and len(m_by)==106
assert set(m_by).issubset(s_by)
for ats,mftr in m_by.items():
    sftr=s_by[ats]
    assert mftr['properties']['web_id']==sftr['properties']['web_id']
    assert mftr['properties']==sftr['properties'] and mftr['geometry']==sftr['geometry']
assert len({f['properties']['web_id'] for f in sf})==120
missing=sorted((set(s_by)-set(m_by)), key=lambda k:s_by[k]['properties']['web_id'])
# Corrected catalog = union, with exact shared records retained once. Source feature-service snapshot supplies 14 missing records.
corrected={'type':'FeatureCollection','features':sorted(sf,key=lambda f:(f['properties']['ATS']))}
(W/'corrected_schools.geojson').write_text(json.dumps(corrected,ensure_ascii=False,indent=2)+'\n')
with open(W/'school_reconciliation_audit.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['ATS','web_id','Name','Building_C','Location_C','map_export_status','resolution'])
    for ats in missing:
        p=s_by[ats]['properties']; w.writerow([ats,p['web_id'],p['Name'],p['Building_C'],p['Location_C'],'absent','retained from feature-service snapshot'])

# Embed exact reconciled data in a dependency-free local explorer.
data=json.dumps(corrected['features'],ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
html=r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Brooklyn School Explorer — reconciled local snapshot</title>
<style>
:root{color-scheme:light;--ink:#172b3a;--muted:#526676;--line:#cbd5df;--panel:#fff;--accent:#075985;--bg:#eef3f7}
*{box-sizing:border-box}body{margin:0;font:15px/1.45 system-ui,-apple-system,Segoe UI,Arial,sans-serif;color:var(--ink);background:var(--bg)}
header{padding:14px 20px;background:#12364a;color:white}h1{font-size:1.35rem;margin:0 0 3px}header p{margin:0;color:#e2edf4;font-size:.92rem}
main{display:grid;grid-template-columns:minmax(0,1fr) minmax(300px,370px);gap:12px;padding:12px;max-width:1600px;margin:auto}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:8px;overflow:hidden}.map-panel{min-height:570px;display:flex;flex-direction:column}
.toolbar{display:flex;gap:7px;flex-wrap:wrap;align-items:center;padding:9px;border-bottom:1px solid var(--line)}button,input{font:inherit}button{padding:6px 10px;border:1px solid #7890a1;border-radius:5px;background:white;color:var(--ink);cursor:pointer}button:hover,button:focus{outline:2px solid #38a3d5;outline-offset:1px}#map{width:100%;height:calc(100vh - 205px);min-height:440px;display:block;background:#f7fafc;touch-action:none;cursor:grab}#map.dragging{cursor:grabbing}.map-caption{padding:7px 10px;border-top:1px solid var(--line);color:var(--muted);font-size:.86rem}
aside{display:flex;flex-direction:column;max-height:calc(100vh - 105px);min-height:570px}.side-head{padding:12px;border-bottom:1px solid var(--line)}.side-head h2{font-size:1.05rem;margin:0 0 8px}.side-head input{width:100%;padding:8px;border:1px solid #8798a5;border-radius:5px}.count{font-size:.84rem;color:var(--muted);margin-top:6px}.records{overflow:auto;flex:1}.record{display:block;width:100%;text-align:left;border:0;border-bottom:1px solid #e1e7ec;border-radius:0;padding:9px 12px;background:white}.record strong{display:block}.record small{display:block;color:var(--muted)}.record[aria-current=true]{background:#e2f2fa;border-left:4px solid var(--accent);padding-left:8px}.detail{padding:11px 12px;border-top:1px solid var(--line);min-height:110px;background:#f8fafb}.detail h3{margin:0 0 5px;font-size:1rem}.detail p{margin:3px 0;font-size:.88rem}.notice{margin:0 12px 12px;padding:10px 12px;background:#fff8df;border:1px solid #d9c77e;border-radius:6px;color:#453d1c;font-size:.86rem}.legend{display:inline-flex;align-items:center;gap:5px}.dot{width:10px;height:10px;border-radius:50%;background:#087e8b;border:1px solid white;box-shadow:0 0 0 1px #345}.sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}
@media(max-width:850px){main{grid-template-columns:1fr}aside{max-height:55vh;min-height:360px}.map-panel{min-height:420px}#map{height:50vh;min-height:330px}}
</style></head><body>
<header><h1>Brooklyn School Explorer</h1><p>Reconciled local snapshot · 120 school records · no external map or network services</p></header>
<main><section class="panel map-panel" aria-label="School point map">
<div class="toolbar"><button id="fit" type="button">Fit all schools</button><button id="zoomIn" type="button" aria-label="Zoom in">＋ Zoom</button><button id="zoomOut" type="button" aria-label="Zoom out">− Zoom</button><span class="legend"><span class="dot"></span> School location</span><span style="margin-left:auto;font-size:.82rem;color:#526676">Drag to pan · wheel/pinch to zoom · select a point</span></div>
<canvas id="map" tabindex="0" role="img" aria-label="Interactive longitude and latitude plot of school locations. Use the searchable record list for an accessible alternative."></canvas>
<div class="map-caption">Schematic geographic point map in longitude/latitude (coordinates shown in the record details); no basemap or boundary data is included.</div>
</section>
<aside class="panel" aria-label="School records"><div class="side-head"><h2>School records</h2><label for="search">Search name, ATS, or building/location code</label><input id="search" type="search" autocomplete="off" placeholder="e.g. P.S. 003 or 13K003"><div id="count" class="count" aria-live="polite"></div></div><div id="records" class="records" role="list"></div><section class="detail" id="detail" aria-live="polite"><p>Select a school from the map or list to see its details.</p></section></aside></main>
<p class="notice"><strong>Data note:</strong> This explorer reconciles only the supplied snapshots; it does not independently establish current school status or the cause of the map-export omissions. See <code>school_reconciliation_audit.csv</code> and <code>corrected_schools.geojson</code> for the record-level audit and data.</p>
<script>
'use strict';
const features=__DATA__;
const canvas=document.getElementById('map'),ctx=canvas.getContext('2d'),search=document.getElementById('search'),records=document.getElementById('records'),count=document.getElementById('count'),detail=document.getElementById('detail');
const R=6378137, toXY=f=>{const [lon,lat]=f.geometry.coordinates;const y=Math.max(-85.05112878,Math.min(85.05112878,lat))*Math.PI/180;return [R*lon*Math.PI/180,R*Math.log(Math.tan(Math.PI/4+y/2))]};
features.forEach(f=>f._xy=toXY(f));
let filtered=features.slice(),selected=null,scale=1,offset=[0,0],drag=null;
const bounds=features.reduce((b,f)=>{let [x,y]=f._xy;return [Math.min(b[0],x),Math.min(b[1],y),Math.max(b[2],x),Math.max(b[3],y)]},[Infinity,Infinity,-Infinity,-Infinity]);
function resize(){const dpr=window.devicePixelRatio||1,rect=canvas.getBoundingClientRect();canvas.width=Math.max(1,Math.round(rect.width*dpr));canvas.height=Math.max(1,Math.round(rect.height*dpr));ctx.setTransform(dpr,0,0,dpr,0,0);draw()}
function baseView(){const w=canvas.clientWidth,h=canvas.clientHeight,pad=35;const dx=bounds[2]-bounds[0]||1,dy=bounds[3]-bounds[1]||1;scale=Math.min((w-2*pad)/dx,(h-2*pad)/dy);offset=[(w-scale*(bounds[0]+bounds[2])/2)/2,(h+scale*(bounds[1]+bounds[3])/2)/2]}
function screen(f){let [x,y]=f._xy;return [offset[0]+scale*x,offset[1]-scale*y]}
function draw(){if(!ctx)return;let w=canvas.clientWidth,h=canvas.clientHeight;ctx.clearRect(0,0,w,h);ctx.fillStyle='#f7fafc';ctx.fillRect(0,0,w,h);
 // Coordinate grid is a visual reference only; no administrative boundaries are implied.
 ctx.strokeStyle='#dfe7ed';ctx.lineWidth=1;ctx.fillStyle='#607382';ctx.font='11px system-ui';
 for(let i=1;i<5;i++){let x=w*i/5,y=h*i/5;ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,h);ctx.stroke();ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(w,y);ctx.stroke()}
 ctx.fillText('Longitude / latitude locations — local snapshot',10,17);
 const matched=new Set(filtered);
 for(const f of features){let [x,y]=screen(f);if(x < -12||y < -12||x>w+12||y>h+12)continue;const active=matched.has(f),sel=f===selected;ctx.beginPath();ctx.arc(x,y,sel?7:4.3,0,2*Math.PI);ctx.fillStyle=sel?'#c2410c':active?'#087e8b':'#a8b7c2';ctx.fill();ctx.lineWidth=sel?2:1;ctx.strokeStyle='#fff';ctx.stroke();if(sel){ctx.lineWidth=2;ctx.strokeStyle='#82310f';ctx.beginPath();ctx.arc(x,y,9,0,2*Math.PI);ctx.stroke()}}
}
function showDetail(f){selected=f;let p=f.properties;detail.innerHTML=`<h3>${esc(p.Name)}</h3><p><strong>ATS:</strong> ${esc(p.ATS)} · <strong>Building:</strong> ${esc(p.Building_C)} · <strong>Location:</strong> ${esc(p.Location_C)}</p><p><strong>Geographic district:</strong> ${esc(String(p.Geographic))}</p><p><strong>Coordinates:</strong> ${f.geometry.coordinates[1].toFixed(6)}, ${f.geometry.coordinates[0].toFixed(6)} (lat, lon)</p>`;renderList();draw()}
function esc(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function renderList(){let q=search.value.trim().toLowerCase();filtered=features.filter(f=>{let p=f.properties;return !q||[p.Name,p.ATS,p.Building_C,p.Location_C,p.web_id].some(x=>String(x).toLowerCase().includes(q))}).sort((a,b)=>a.properties.ATS.localeCompare(b.properties.ATS));count.textContent=`${filtered.length} of ${features.length} records`;records.replaceChildren();for(const f of filtered){let p=f.properties,b=document.createElement('button');b.type='button';b.className='record';b.setAttribute('role','listitem');b.setAttribute('aria-current',String(f===selected));b.innerHTML=`<strong>${esc(p.Name)}</strong><small>${esc(p.ATS)} · Building ${esc(p.Building_C)} · Location ${esc(p.Location_C)}</small>`;b.addEventListener('click',()=>{showDetail(f);let [x,y]=screen(f);if(x<0||x>canvas.clientWidth||y<0||y>canvas.clientHeight){offset[0]+=canvas.clientWidth/2-x;offset[1]+=canvas.clientHeight/2-y;draw()} });records.append(b)}draw()}
function zoom(factor,cx=canvas.clientWidth/2,cy=canvas.clientHeight/2){offset=[cx+(offset[0]-cx)*factor,cy+(offset[1]-cy)*factor];scale*=factor;draw()}
search.addEventListener('input',renderList);document.getElementById('fit').addEventListener('click',()=>{baseView();draw()});document.getElementById('zoomIn').addEventListener('click',()=>zoom(1.35));document.getElementById('zoomOut').addEventListener('click',()=>zoom(1/1.35));
canvas.addEventListener('wheel',e=>{e.preventDefault();const r=canvas.getBoundingClientRect();zoom(e.deltaY<0?1.15:1/1.15,e.clientX-r.left,e.clientY-r.top)},{passive:false});canvas.addEventListener('pointerdown',e=>{drag=[e.clientX,e.clientY];canvas.setPointerCapture(e.pointerId);canvas.classList.add('dragging')});canvas.addEventListener('pointermove',e=>{if(drag){offset[0]+=e.clientX-drag[0];offset[1]+=e.clientY-drag[1];drag=[e.clientX,e.clientY];draw()}});canvas.addEventListener('pointerup',e=>{if(!drag)return;const moved=Math.hypot(e.clientX-drag[0],e.clientY-drag[1]);drag=null;canvas.classList.remove('dragging');if(moved>3)return;const r=canvas.getBoundingClientRect(),mx=e.clientX-r.left,my=e.clientY-r.top;let near=null,d=14;for(const f of features){let [x,y]=screen(f),dd=Math.hypot(x-mx,y-my);if(dd<d){d=dd;near=f}}if(near)showDetail(near)});canvas.addEventListener('keydown',e=>{if(e.key==='+'||e.key==='='){zoom(1.2);e.preventDefault()}else if(e.key==='-'){zoom(1/1.2);e.preventDefault()}else if(e.key==='Escape'){selected=null;detail.innerHTML='<p>Select a school from the map or list to see its details.</p>';renderList()}});
window.addEventListener('resize',resize);baseView();resize();renderList();
</script></body></html>'''.replace('__DATA__',data)
(W/'corrected_local_explorer.html').write_text(html,encoding='utf-8')
# Manifest and inspectable work record
manifest={
 'title':'Brooklyn School Explorer — reconciled local snapshot',
 'inputs':{'feature_service_snapshot':'data/web_service_features.geojson','map_export_snapshot':'data/web_map_features.geojson','map_config':'data/web_map_config.json'},
 'counts':{'feature_service':len(sf),'map_export':len(mf),'matched_exact_records':len(m_by),'service_only_records':len(missing),'map_only_records':0,'reconciled_union':len(corrected['features'])},
 'join_key':'ATS (unique in both snapshots); web_id cross-checked',
 'comparison':'All 106 shared ATS records have identical properties and geometries. Map export is an exact subset of feature-service snapshot.',
 'resolution':'Retain all 120 feature-service snapshot records once; map-only records are zero. No cause for map-export omissions inferred.',
 'assumptions':['Coordinate positions are treated as GeoJSON longitude/latitude consistent with the supplied Longitude/Latitude attributes; source files do not declare CRS metadata.','Snapshot time and source record currency are not supplied; this is reconciliation of supplied snapshots, not independent current-status verification.'],
 'outputs':['corrected_schools.geojson','school_reconciliation_audit.csv','corrected_local_explorer.html','reconciliation_manifest.json']}
(W/'reconciliation_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
state={'objective':'Reconcile school records in supplied feature-service and map-export snapshots; produce defensible corrected local explorer.',
'definitions':{'record_identity':'ATS; verified unique in each snapshot and cross-checked against web_id','snapshot_populations':'120 feature-service GeoJSON points; 106 map-export GeoJSON points','output_population':'deduplicated union across snapshots'},
'method':'Exact key-based comparison on ATS, cross-check web_id, then compare all properties and geometry; preserve the complete service snapshot because map features are an exact subset.',
'required_inputs':[{'path':'data/web_service_features.geojson','observed_count':120,'units':'point features','provenance':'provided local snapshot; timestamp not supplied'},{'path':'data/web_map_features.geojson','observed_count':106,'units':'point features','provenance':'provided local snapshot; timestamp not supplied'},{'path':'data/web_map_config.json','provenance':'provided local config; local_only true'}],
'verified_evidence':['ATS is unique within both snapshots; web_id also unique.','106/106 matched records exactly agree in properties and geometry.','14 ATS records occur only in feature-service snapshot; zero map-only records.','All point geometries agree with Longitude/Latitude attributes within 1e-8 degrees.'],
'artifacts':['corrected_schools.geojson','school_reconciliation_audit.csv','corrected_local_explorer.html','reconciliation_manifest.json'],
'completed_operations':['Exact matching and set-difference counts','Validated schema, point type, key uniqueness and shared-record equality','Generated union dataset, missing-record audit and no-network local explorer'],
'unresolved_assumptions':['No snapshot dates or data dictionary supplied.','No authoritative external reference used to verify current school status or explain omissions.','GeoJSON coordinate convention inferred from coordinate order and matching attributes; CRS not explicitly declared.'],
'validation_gates':{'all_map_records_present':True,'no_map_only_unresolved':True,'shared_record_conflicts':0,'unique_output_ATS':len({f['properties']['ATS'] for f in corrected['features']})==120,'explorer_embeds_corrected_record_count': 'const features='+data in html,'external_runtime_dependencies':False},
'next_action':'Deliver artifacts and explicitly scope conclusion to snapshot reconciliation.'}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2)+'\n')
print(json.dumps({'missing':len(missing),'missing_ids':[s_by[k]['properties']['web_id'] for k in missing], 'output_bytes':{p.name:p.stat().st_size for p in [W/'corrected_schools.geojson',W/'school_reconciliation_audit.csv',W/'corrected_local_explorer.html',W/'reconciliation_manifest.json']},'corrected_count':len(corrected['features']),'html_embedded_count':len(data)},indent=2))
