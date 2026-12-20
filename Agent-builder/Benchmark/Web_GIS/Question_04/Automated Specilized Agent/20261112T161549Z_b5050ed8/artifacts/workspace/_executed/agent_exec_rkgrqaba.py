import os,json,html
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE'])
data=json.load(open(W/'reconciled_school_records.geojson'))
features=data['features']
records=[]
for f in features:
 p=f['properties']; lon,lat=f['geometry']['coordinates']
 records.append({'ATS':p['ATS'],'web_id':p['web_id'],'Name':p['Name'],'Building_C':p['Building_C'],'Location_C':p['Location_C'],'Geographic':p['Geographic'],'Latitude':p['Latitude'],'Longitude':p['Longitude'],'lon':lon,'lat':lat,'in_service':p['in_feature_service_snapshot'],'in_map':p['in_map_export_snapshot'],'status':p['snapshot_reconciliation']})
json_data=json.dumps(records,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
page=r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Brooklyn School Explorer — reconciled snapshots</title>
<style>
:root{color-scheme:light;--ink:#172b3a;--muted:#526777;--line:#ccd7df;--panel:#f5f8fa;--accent:#0b657a;--warn:#a65a00}
*{box-sizing:border-box}body{margin:0;font:16px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--ink);background:#fff}header{padding:1rem max(1rem,calc((100vw - 1280px)/2));background:#123746;color:#fff}header h1{margin:.1rem 0;font-size:1.6rem}header p{margin:.25rem 0 0;max-width:85ch;color:#e5eff3}.wrap{max-width:1280px;margin:auto;padding:1rem}.notice{padding:.8rem 1rem;margin:.5rem 0 1rem;background:#fff8e8;border-left:5px solid #d18a19}.stats{display:flex;gap:.65rem;flex-wrap:wrap;margin:.75rem 0}.stat{border:1px solid var(--line);border-radius:.45rem;padding:.55rem .8rem;background:#fff}.stat b{font-size:1.15rem;display:block}.tools{display:flex;gap:.7rem;flex-wrap:wrap;align-items:end;margin:.8rem 0}.tools label{display:grid;gap:.2rem;font-weight:600}.tools input,.tools select{font:inherit;padding:.48rem;border:1px solid #7d929f;border-radius:.3rem;min-width:12rem}.tools input{min-width:min(28rem,85vw)}button{font:inherit;color:var(--ink)}.grid{display:grid;grid-template-columns:minmax(0,1.65fr) minmax(280px,.8fr);gap:1rem;align-items:start}.panel{border:1px solid var(--line);border-radius:.5rem;background:white;overflow:hidden}.panel h2{font-size:1.1rem;margin:0;padding:.7rem .9rem;background:var(--panel);border-bottom:1px solid var(--line)}.map-wrap{padding:.5rem}.map-caption{padding:.2rem .75rem .7rem;color:var(--muted);font-size:.9rem}svg{display:block;width:100%;height:auto;background:#fbfdfe;border:1px solid #e3ebef;touch-action:manipulation}.gridline{stroke:#dce5ea;stroke-width:1}.axis{stroke:#637985;stroke-width:1.3}.ticktext{fill:#405965;font-size:12px}.axislabel{fill:#263f4b;font-size:13px;font-weight:600}.marker{cursor:pointer;outline:none}.marker circle{stroke-width:2}.marker:focus circle,.marker:hover circle{stroke:#050505;stroke-width:4}.legend{display:flex;gap:1rem;flex-wrap:wrap;padding:.4rem .8rem;color:var(--muted);font-size:.9rem}.swatch{display:inline-block;width:.85rem;height:.85rem;border-radius:50%;vertical-align:-.1rem;margin-right:.25rem;border:1px solid #344}.ring{display:inline-block;width:.85rem;height:.85rem;border-radius:50%;border:3px solid #a65a00;vertical-align:-.1rem;margin-right:.25rem}.detail{padding:.85rem}.detail h3{margin:.1rem 0 .5rem}.detail dl{display:grid;grid-template-columns:max-content 1fr;gap:.25rem .8rem;margin:.4rem 0}.detail dt{font-weight:650}.detail dd{margin:0;overflow-wrap:anywhere}.record-list{max-height:560px;overflow:auto;border-top:1px solid var(--line)}.record-row{display:block;text-align:left;width:100%;border:0;border-bottom:1px solid #e3eaee;background:#fff;padding:.6rem .75rem;cursor:pointer}.record-row:hover,.record-row:focus{background:#edf6f8;outline:2px solid #16718a;outline-offset:-2px}.record-row[aria-current=true]{background:#e3f1f4}.record-row small{display:block;color:var(--muted)}.tag{display:inline-block;font-size:.78rem;padding:.08rem .4rem;border-radius:1rem;background:#e8eef2;margin-left:.3rem}.tag.warn{background:#fff0d7;color:#7c4000}.empty{padding:1rem;color:var(--muted)}.foot{font-size:.9rem;color:var(--muted);margin:1rem 0}.sr-only{position:absolute!important;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}
@media(max-width:850px){.grid{grid-template-columns:1fr}.record-list{max-height:380px}.tools label{flex:1}.tools input,.tools select{width:100%;min-width:0}}
</style></head>
<body><header><h1>Brooklyn School Explorer</h1><p>Local reconciliation of the supplied feature-service and map-export snapshots. This explorer includes their record union; it is not an independent validation of the underlying school register.</p></header>
<main class="wrap">
<div class="notice"><strong>How to read snapshot status:</strong> “In both snapshots” means matching ATS and web_id with identical supplied attributes and point geometry. “Feature-service snapshot only” means the record appears in that file but not in the supplied map export; it does not establish why it is absent.</div>
<div class="stats" aria-live="polite"><div class="stat"><b id="statTotal">—</b>records in union</div><div class="stat"><b id="statBoth">—</b>in both snapshots</div><div class="stat"><b id="statService">—</b>feature-service snapshot only</div><div class="stat"><b id="statMap">—</b>map-export snapshot only</div><div class="stat"><b id="statShown">—</b>currently shown</div></div>
<div class="tools"><label>Search schools<input id="search" type="search" placeholder="Name, ATS, code or web_id" autocomplete="off"></label><label>Geographic code<select id="geo"><option value="">All codes</option></select></label><label>Snapshot presence<select id="presence"><option value="">All records</option><option value="both">In both snapshots</option><option value="service">Feature-service snapshot only</option><option value="map">Map-export snapshot only</option></select></label><button id="clear" type="button">Clear filters</button></div>
<div class="grid"><section class="panel" aria-labelledby="mapheading"><h2 id="mapheading">School-record locations</h2><div class="map-wrap"><svg id="map" viewBox="0 0 900 570" role="img" aria-labelledby="svgtitle svgdesc"><title id="svgtitle">School point locations by supplied coordinates</title><desc id="svgdesc">Interactive coordinate plot. Coincident school records are grouped at their exact shared coordinates; select a marker to see the records there.</desc></svg></div><div class="legend" id="legend"><span><i class="ring"></i>feature-service snapshot only</span><span>Marker number = records at the exact same coordinate; points are not offset.</span></div><p class="map-caption">Coordinate plot only—not a street basemap. Coordinates are plotted as supplied longitude/latitude with a local equirectangular display approximation. CRS metadata is absent; no distance or area measurement is implied. “Geographic” values are shown as source codes without interpretation.</p></section>
<section class="panel" aria-labelledby="detailheading"><h2 id="detailheading">Selected record / records at location</h2><div class="detail" id="detail" aria-live="polite">Select a point or a school in the list.</div><div class="record-list" id="list" aria-label="Filtered school records"></div></section></div>
<p class="foot">Source snapshots have no supplied observation/update dates. The map export contains a subset of the feature-service snapshot as supplied; the regular pattern in the missing web_id suffixes is recorded in the accompanying report as an observation, not an explanation. Duplicate Building_C values and shared coordinates are preserved because school records are not building records.</p>
</main>
<script>
'use strict';
const DATA = __DATA__;
const colors={'13':'#007c91','14':'#7652a1','15':'#b76a00','17':'#596773'};
const byATS=new Map(DATA.map(d=>[d.ATS,d]));
const geoEl=document.getElementById('geo');
[...new Set(DATA.map(d=>String(d.Geographic)))].sort((a,b)=>Number(a)-Number(b)).forEach(g=>{const o=document.createElement('option');o.value=g;o.textContent='Code '+g;geoEl.appendChild(o)});
document.getElementById('statTotal').textContent=DATA.length;
document.getElementById('statBoth').textContent=DATA.filter(d=>d.in_service&&d.in_map).length;
document.getElementById('statService').textContent=DATA.filter(d=>d.in_service&&!d.in_map).length;
document.getElementById('statMap').textContent=DATA.filter(d=>!d.in_service&&d.in_map).length;
let selectedATS=null;
function statusLabel(d){return d.in_service&&d.in_map?'In both snapshots':d.in_service?'Feature-service snapshot only':'Map-export snapshot only'}
function filtered(){const q=document.getElementById('search').value.trim().toLowerCase(),g=geoEl.value,s=document.getElementById('presence').value;return DATA.filter(d=>{
 const matchText=!q||[d.Name,d.ATS,d.web_id,d.Building_C,d.Location_C,String(d.Geographic)].some(v=>String(v).toLowerCase().includes(q));
 const matchGeo=!g||String(d.Geographic)===g;
 const matchStatus=!s||(s==='both'&&d.in_service&&d.in_map)||(s==='service'&&d.in_service&&!d.in_map)||(s==='map'&&!d.in_service&&d.in_map);
 return matchText&&matchGeo&&matchStatus;
})}
function esc(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function detail(d, group){const box=document.getElementById('detail');
 if(group){box.innerHTML='<p><strong>'+group.length+' school record'+(group.length===1?'':'s')+'</strong> share these exact coordinates.</p><div>'+group.map(x=>'<button class="record-row" type="button" data-ats="'+esc(x.ATS)+'"><strong>'+esc(x.Name)+'</strong><small>ATS '+esc(x.ATS)+' · '+esc(statusLabel(x))+'</small></button>').join('')+'</div>';box.querySelectorAll('[data-ats]').forEach(b=>b.addEventListener('click',()=>select(b.dataset.ats)));return}
 if(!d){box.textContent='Select a point or a school in the list.';return}
 box.innerHTML='<h3>'+esc(d.Name)+'</h3><dl><dt>ATS</dt><dd>'+esc(d.ATS)+'</dd><dt>Snapshot status</dt><dd>'+esc(statusLabel(d))+'</dd><dt>Building_C</dt><dd>'+esc(d.Building_C)+'</dd><dt>Location_C</dt><dd>'+esc(d.Location_C)+'</dd><dt>Geographic code</dt><dd>'+esc(d.Geographic)+'</dd><dt>Coordinates</dt><dd>'+esc(d.lon)+', '+esc(d.lat)+' (longitude, latitude)</dd><dt>web_id</dt><dd>'+esc(d.web_id)+'</dd></dl>';
}
function select(ats){selectedATS=ats;const d=byATS.get(ats);detail(d,null);renderList();renderMap()}
function renderList(){const rows=filtered();document.getElementById('statShown').textContent=rows.length;const el=document.getElementById('list');if(!rows.length){el.innerHTML='<p class="empty">No records match these filters.</p>';return}el.innerHTML=rows.map(d=>'<button type="button" class="record-row" data-ats="'+esc(d.ATS)+'" aria-current="'+(d.ATS===selectedATS)+'"><strong>'+esc(d.Name)+'</strong><small>ATS '+esc(d.ATS)+' · Geographic '+esc(d.Geographic)+' <span class="tag '+((d.in_service&&!d.in_map)?'warn':'')+'">'+esc(statusLabel(d))+'</span></small></button>').join('');el.querySelectorAll('[data-ats]').forEach(b=>b.addEventListener('click',()=>select(b.dataset.ats)))}
function renderMap(){const svg=document.getElementById('map');svg.querySelectorAll('.drawn').forEach(e=>e.remove());const rows=filtered();if(!rows.length)return;
 const W=900,H=570,pad={l:72,r:24,t:24,b:60},innerW=W-pad.l-pad.r,innerH=H-pad.t-pad.b,lat0=rows.reduce((s,d)=>s+d.lat,0)/rows.length,cos=Math.cos(lat0*Math.PI/180);
 const xx=rows.map(d=>d.lon*cos),yy=rows.map(d=>d.lat);let xmin=Math.min(...xx),xmax=Math.max(...xx),ymin=Math.min(...yy),ymax=Math.max(...yy);if(xmax===xmin){xmin-=.01;xmax+=.01}if(ymax===ymin){ymin-=.01;ymax+=.01}
 const dx=xmax-xmin,dy=ymax-ymin,scale=Math.min(innerW/dx,innerH/dy),plotW=dx*scale,plotH=dy*scale,x0=pad.l+(innerW-plotW)/2,y0=pad.t+(innerH-plotH)/2;
 const X=x=>x0+(x-xmin)*scale,Y=y=>y0+plotH-(y-ymin)*scale;
 const add=(name,attrs,parent=svg)=>{const e=document.createElementNS('http://www.w3.org/2000/svg',name);Object.entries(attrs).forEach(([k,v])=>e.setAttribute(k,v));e.classList.add('drawn');parent.appendChild(e);return e};
 // Frame, coordinate ticks and grids: labels remain geographic lon/lat.
 add('rect',{x:x0,y:y0,width:plotW,height:plotH,fill:'#fbfdfe',stroke:'#8ba0aa'});
 for(let i=0;i<=4;i++){const frac=i/4;const lon=(Math.min(...rows.map(d=>d.lon))+(Math.max(...rows.map(d=>d.lon))-Math.min(...rows.map(d=>d.lon)))*frac);const x=X(lon*cos);add('line',{x1:x,y1:y0,x2:x,y2:y0+plotH,class:'gridline'});let t=add('text',{x,y:y0+plotH+19,'text-anchor':'middle',class:'ticktext'});t.textContent=lon.toFixed(3)+'°';
 const lat=ymin+dy*frac,y=Y(lat);add('line',{x1:x0,y1:y,x2:x0+plotW,y2:y,class:'gridline'});let ty=add('text',{x:x0-8,y:y+4,'text-anchor':'end',class:'ticktext'});ty.textContent=lat.toFixed(3)+'°';}
 let xlabel=add('text',{x:x0+plotW/2,y:H-12,'text-anchor':'middle',class:'axislabel'});xlabel.textContent='Longitude (degrees)';
 let ylabel=add('text',{x:17,y:y0+plotH/2,transform:'rotate(-90 17 '+(y0+plotH/2)+')','text-anchor':'middle',class:'axislabel'});ylabel.textContent='Latitude (degrees)';
 const groups=new Map();rows.forEach(d=>{const k=d.lon+'|'+d.lat;if(!groups.has(k))groups.set(k,[]);groups.get(k).push(d)});
 for(const group of groups.values()){const d=group[0],g=add('g',{class:'marker',tabindex:'0',role:'button','aria-label':group.length+' school record'+(group.length===1?'':'s')+' at longitude '+d.lon+', latitude '+d.lat+'. '+group.map(x=>x.Name+' (ATS '+x.ATS+')').join('; ')});g.setAttribute('transform','translate('+X(d.lon*cos)+' '+Y(d.lat)+')');const fill=colors[String(d.Geographic)]||'#596773';const serviceOnly=group.some(x=>x.in_service&&!x.in_map);add('circle',{r:group.length>1?11:7,fill,stroke:serviceOnly?'#a65a00':'#263f4b','stroke-width':serviceOnly?3:1.6},g);if(group.length>1){let t=add('text',{x:0,y:4,'text-anchor':'middle',fill:'#fff','font-size':10,'font-weight':700,'pointer-events':'none'},g);t.textContent=group.length}g.addEventListener('click',()=>{if(group.length===1)select(group[0].ATS);else detail(null,group)});g.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();if(group.length===1)select(group[0].ATS);else detail(null,group)}});}
}
for(const el of [document.getElementById('search'),geoEl,document.getElementById('presence')])el.addEventListener('input',()=>{renderList();renderMap()});document.getElementById('presence').addEventListener('change',()=>{renderList();renderMap()});document.getElementById('clear').addEventListener('click',()=>{document.getElementById('search').value='';geoEl.value='';document.getElementById('presence').value='';renderList();renderMap()});
renderList();renderMap();
</script></body></html>'''.replace('__DATA__',json_data)
(W/'brooklyn_school_explorer.html').write_text(page,encoding='utf-8')
print('HTML bytes', (W/'brooklyn_school_explorer.html').stat().st_size,'embedded records',len(records))