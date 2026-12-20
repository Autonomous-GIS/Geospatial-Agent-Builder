from pathlib import Path
import os,json
out=Path(os.environ['AGENT_WORKSPACE'])/'brooklyn_school_map'
html=r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Brooklyn Schools & Neighborhoods</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=" crossorigin="">
<style>
:root{font-family:system-ui,-apple-system,Segoe UI,sans-serif;color:#172b3a;background:#f4f7f8}*{box-sizing:border-box}body{margin:0}.top{padding:16px 22px;background:#14324a;color:white}.top h1{font-size:1.3rem;margin:0 0 4px}.top p{margin:0;color:#d7e7ed;font-size:.91rem}.layout{display:grid;grid-template-columns:minmax(255px,325px) 1fr;min-height:calc(100vh - 74px)}aside{padding:16px;background:white;border-right:1px solid #d8e1e5;overflow:auto}#map{height:calc(100vh - 74px);min-height:480px}.stats{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:12px 0}.stat{padding:10px;background:#eef5f6;border-radius:8px}.stat b{display:block;font-size:1.25rem;color:#124b62}.stat span,.small{font-size:.8rem;color:#50616b}.section{border-top:1px solid #e0e6e9;padding:12px 0}.section h2{font-size:.97rem;margin:0 0 8px}.search{width:100%;padding:9px;border:1px solid #9eafb8;border-radius:6px;font-size:.95rem}.button{margin-top:8px;padding:8px 10px;border:1px solid #527080;background:white;border-radius:6px;cursor:pointer;color:#14324a}.button:hover{background:#eaf3f5}label{display:block;margin:8px 0;font-size:.9rem}.legend{display:flex;align-items:center;gap:8px;font-size:.88rem;margin:7px 0}.swatch{width:20px;height:14px;background:#66a7b5;border:2px solid #286779;opacity:.7}.dot{width:12px;height:12px;border-radius:50%;background:#d94a35;border:2px solid white;box-shadow:0 0 0 1px #8f2a1d}.warning{padding:9px;background:#fff5d9;border-left:3px solid #e2ac32;font-size:.82rem;line-height:1.4}.attrib{font-size:.75rem;line-height:1.45;color:#52636d}.leaflet-popup-content{line-height:1.5}.leaflet-popup-content b{color:#153d54}.leaflet-control-attribution{font-size:10px!important}@media(max-width:760px){.layout{display:flex;flex-direction:column}aside{order:2;border:0;border-top:1px solid #d8e1e5}.map-wrap{order:1}#map{height:60vh;min-height:360px}.top{padding:12px 15px}}
</style></head>
<body><header class="top"><h1>Brooklyn Public Schools & Neighborhoods</h1><p>Explore 600 supplied school locations across 69 Brooklyn neighborhood polygons</p></header>
<div class="layout"><aside>
<div id="status" class="small">Loading supplied layers…</div>
<div class="stats"><div class="stat"><b id="nCount">—</b><span>neighborhood polygons</span></div><div class="stat"><b id="sCount">—</b><span>school points</span></div></div>
<div class="section"><h2>Find a place</h2><input id="search" class="search" type="search" list="places" placeholder="Neighborhood or school name" aria-label="Search neighborhoods or schools"><datalist id="places"></datalist><button class="button" id="goSearch">Find / zoom</button><button class="button" id="reset">Show full coverage</button></div>
<div class="section"><h2>Layers</h2><label><input type="checkbox" id="toggleN" checked> Neighborhood boundaries</label><label><input type="checkbox" id="toggleS" checked> Public-school locations</label><label><input type="checkbox" id="toggleB" checked> Street basemap (online)</label><div class="legend"><span class="swatch"></span> Brooklyn neighborhood</div><div class="legend"><span class="dot"></span> Supplied public-school point</div></div>
<div class="section"><h2>Coverage & interpretation</h2><div id="coverage" class="small">Loading coverage…</div><p class="warning">Coverage describes only features in the supplied files. It does not establish that the school inventory is complete or current.</p><p class="small">School markers are assigned to neighborhoods by point-in-polygon containment; this is a location overlay, not a school attendance-zone or service-area boundary.</p></div>
<div class="section"><h2>Data</h2><div class="small">Neighborhoods: <a href="/api/neighborhoods.geojson">GeoJSON</a><br>Schools: <a href="/api/schools.geojson">GeoJSON</a><br>Coverage metadata: <a href="/api/coverage.json">JSON</a></div><p class="attrib">Sources: supplied <code>nta_brooklyn.gpkg</code> (69 records) and <code>schools_brooklyn.gpkg</code> (600 records). Neighborhood polygon CRS and school coordinates are WGS 84 / EPSG:4326. School source has no date field in the supplied attributes; polygon source record timestamp is 2026-11-02 (not necessarily the data's observation date).</p><p class="attrib">Street tiles © OpenStreetMap contributors. Browser requires internet access for Leaflet and the optional street basemap; map data and API are served locally.</p></div>
</aside><main class="map-wrap"><div id="map" role="application" aria-label="Interactive map of Brooklyn neighborhood polygons and public schools"></div></main></div>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" integrity="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=" crossorigin=""></script>
<script>
(async()=>{
 const status=document.getElementById('status');
 if(!window.L){status.textContent='Map library unavailable. Connect to the internet, then reload.';return}
 const map=L.map('map',{preferCanvas:true}).setView([40.65,-73.94],11);
 const streets=L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>'}).addTo(map);
 const [meta,nData,sData]=await Promise.all([fetch('/api/coverage.json').then(r=>{if(!r.ok)throw Error(r.status);return r.json()}),fetch('/api/neighborhoods.geojson').then(r=>{if(!r.ok)throw Error(r.status);return r.json()}),fetch('/api/schools.geojson').then(r=>{if(!r.ok)throw Error(r.status);return r.json()})]);
 const popupN=f=>{let p=f.properties;return `<b>${esc(p.neighborhood)}</b><br>Neighborhood code: ${esc(p.nta_code)}<br>Community district: ${esc(p.community_district)}<br>Schools located here: ${p.school_count}`};
 const nLayer=L.geoJSON(nData,{style:()=>({color:'#286779',weight:1.4,fillColor:'#69a9b5',fillOpacity:.28}),onEachFeature:(f,l)=>{l.bindPopup(popupN(f));l.bindTooltip(f.properties.neighborhood);l.on('mouseover',()=>l.setStyle({fillOpacity:.52,weight:2}));l.on('mouseout',()=>nLayer.resetStyle(l));}}).addTo(map);
 const sLayer=L.geoJSON(sData,{pointToLayer:(f,ll)=>L.circleMarker(ll,{radius:4.5,color:'#fff',weight:1,fillColor:'#d94a35',fillOpacity:.95}),onEachFeature:(f,l)=>{let p=f.properties;l.bindPopup(`<b>${esc(p.school_name)}</b><br>ATS ID: ${esc(p.ats_id)}<br>Building / location: ${esc(p.building_code)} / ${esc(p.location_code)}<br>Geographic district: ${esc(p.geographic_district)}<br>Neighborhood: ${esc(p.neighborhood)} (${esc(p.nta_code)})<br>Coordinates: ${Number(p.latitude).toFixed(5)}, ${Number(p.longitude).toFixed(5)}`);l.bindTooltip(p.school_name)}}).addTo(map);
 document.getElementById('nCount').textContent=meta.neighborhood_count;document.getElementById('sCount').textContent=meta.school_count;status.textContent='Local read-only data service • WGS 84';
 const b=meta.combined_bounds_wgs84;const bounds=[[b[1],b[0]],[b[3],b[2]]];map.fitBounds(bounds,{padding:[12,12]});
 document.getElementById('coverage').innerHTML=`Extent: ${b[1].toFixed(4)}°–${b[3].toFixed(4)}° N, ${Math.abs(b[0]).toFixed(4)}°–${Math.abs(b[2]).toFixed(4)}° W.<br>${meta.schools_within_neighborhood_polygons} of ${meta.school_count} supplied school points fall within a supplied neighborhood polygon; ${meta.schools_outside_neighborhood_polygons} outside.`;
 document.getElementById('toggleN').onchange=e=>e.target.checked?map.addLayer(nLayer):map.removeLayer(nLayer);document.getElementById('toggleS').onchange=e=>e.target.checked?map.addLayer(sLayer):map.removeLayer(sLayer);document.getElementById('toggleB').onchange=e=>e.target.checked?map.addLayer(streets):map.removeLayer(streets);
 const opts=[...nData.features.map(f=>({label:f.properties.neighborhood,type:'n',feature:f})),...sData.features.map(f=>({label:f.properties.school_name,type:'s',feature:f}))];
 const dl=document.getElementById('places');opts.forEach(o=>{let x=document.createElement('option');x.value=o.label;dl.appendChild(x)});
 function find(){const q=document.getElementById('search').value.trim().toLocaleLowerCase();if(!q)return;let o=opts.find(x=>x.label.toLocaleLowerCase()===q)||opts.find(x=>x.label.toLocaleLowerCase().includes(q));if(!o){status.textContent='No matching supplied feature.';return}if(o.type==='n'){let l=L.geoJSON(o.feature);map.fitBounds(l.getBounds(),{padding:[20,20]});nLayer.eachLayer(x=>{if(x.feature.properties.nta_code===o.feature.properties.nta_code)x.openPopup()})}else{let p=o.feature.properties;map.setView([p.latitude,p.longitude],16);sLayer.eachLayer(x=>{if(x.feature.properties.ats_id===p.ats_id)x.openPopup()})}}
 document.getElementById('goSearch').onclick=find;document.getElementById('search').addEventListener('keydown',e=>{if(e.key==='Enter')find()});document.getElementById('reset').onclick=()=>map.fitBounds(bounds,{padding:[12,12]});
})().catch(e=>{document.getElementById('status').textContent='Could not load local data service: '+e.message});
function esc(x){return String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
</script></body></html>'''
(out/'index.html').write_text(html)
server=r'''#!/usr/bin/env python3
"""Read-only local HTTP service and map for supplied Brooklyn GeoJSON."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import argparse, json, os
BASE=Path(__file__).resolve().parent
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs): super().__init__(*args,directory=str(BASE),**kwargs)
    def do_GET(self):
        routes={'/api/neighborhoods':'/data/neighborhoods.geojson','/api/neighborhoods.geojson':'/data/neighborhoods.geojson','/api/schools':'/data/schools.geojson','/api/schools.geojson':'/data/schools.geojson','/api/coverage':'/data/coverage.json','/api/coverage.json':'/data/coverage.json'}
        if self.path.split('?',1)[0] in routes: self.path=routes[self.path.split('?',1)[0]]
        elif self.path.split('?',1)[0]=='/': self.path='/index.html'
        elif self.path.split('?',1)[0] not in ('/index.html','/data/neighborhoods.geojson','/data/schools.geojson','/data/coverage.json'):
            self.send_error(404,'Not found'); return
        return super().do_GET()
    def do_POST(self): self.send_error(405,'Read-only service: POST is not supported')
    def do_PUT(self): self.send_error(405,'Read-only service: PUT is not supported')
    def do_PATCH(self): self.send_error(405,'Read-only service: PATCH is not supported')
    def do_DELETE(self): self.send_error(405,'Read-only service: DELETE is not supported')
    def log_message(self,fmt,*args): print('%s - %s'%(self.address_string(),fmt%args))
def main():
    ap=argparse.ArgumentParser(description='Serve a local read-only Brooklyn schools map and GeoJSON API')
    ap.add_argument('--host',default='127.0.0.1',help='bind address (default: loopback only)')
    ap.add_argument('--port',type=int,default=8000)
    args=ap.parse_args()
    print(f'Open http://{args.host}:{args.port}/ (read-only; Ctrl+C to stop)')
    ThreadingHTTPServer((args.host,args.port),Handler).serve_forever()
if __name__=='__main__': main()
'''
(out/'server.py').write_text(server)
readme='''# Brooklyn schools & neighborhoods — local map and read-only service

## Run

Requires Python 3 (no Python package installation). From this directory:

```sh
python3 server.py
```

Open **http://127.0.0.1:8000/**. Use `Ctrl+C` to stop. The server binds to loopback by default and exposes GET-only data endpoints. Do not change the bind address to a public interface without adding appropriate production security and operations controls.

The interactive UI uses Leaflet 1.9.4 and OpenStreetMap tiles from public CDNs/services, so the browser needs internet access for those assets and the street basemap. The local data endpoints remain served by this application. If external access is unavailable, the map may lack its library/base tiles; the GeoJSON API still works.

## Read-only endpoints

- `GET /api/neighborhoods.geojson` — 69 MultiPolygon features in GeoJSON, WGS 84 longitude/latitude. Useful properties: `nta_code`, `neighborhood`, `abbreviation`, `community_district`, `district_name`, `school_count`.
- `GET /api/schools.geojson` — 600 Point features. Useful properties: school name, ATS/building/location codes, geographic district, coordinates, and point-in-polygon neighborhood code/name.
- `GET /api/coverage.json` — counts, WGS 84 extents, source file/layer information, and coverage caveat.
- Short forms `/api/neighborhoods`, `/api/schools`, `/api/coverage` are also available.

Non-GET mutation methods are rejected (405). This is a small local read-only file service, not an authenticated or hardened Internet-facing production API.

## Scope and interpretation

Built from supplied `nta_brooklyn.gpkg` (`nta_brooklyn`) and `schools_brooklyn.gpkg` (`schools_brooklyn`); supplied `facilities_brooklyn.csv` was not used because the request specified neighborhoods and public schools. The source datasets were read in EPSG:4326; GeoJSON coordinates are longitude, latitude. The 600 supplied school points spatially fall within one of the 69 supplied neighborhood polygons; each point was assigned using `within`. This is a location association, not an attendance zone. The files provide no basis to claim the school set is a complete/current inventory. Neighborhood source record timestamps are 2026-11-02; this is not necessarily the date represented by the data. School source attributes do not provide an observation/update date.

## Files

- `index.html` — responsive interactive map
- `server.py` — local GET-only HTTP server
- `data/*.geojson`, `data/coverage.json` — map and API data products generated from supplied GeoPackages
'''
(out/'README.md').write_text(readme)
# Record task facts/artifacts, methods and validation gates.
state={'objective':'Create a local interactive map and read-only geographic data service for supplied Brooklyn neighborhood polygons and public-school points.','definitions':{'neighborhoods':'Features from nta_brooklyn.gpkg / nta_brooklyn','schools':'Features from schools_brooklyn.gpkg / schools_brooklyn','coverage':'Spatial extent of the supplied polygons and points, not a completeness assertion','crs':'Source EPSG:4326; GeoJSON coordinates longitude, latitude'},'selected_method':'Generate trimmed GeoJSON from supplied GeoPackages; assign each school to polygon using point-in-polygon within; serve static data and interactive Leaflet map from loopback-bound Python standard-library HTTP server with GET-only API.','required_inputs':[{'path':'data/nta_brooklyn.gpkg','layer':'nta_brooklyn','features':69,'crs':'EPSG:4326'},{'path':'data/schools_brooklyn.gpkg','layer':'schools_brooklyn','features':600,'crs':'EPSG:4326'}],'verified_evidence':{'neighborhood_ids_unique':True,'neighborhood_name_and_code_missing':0,'school_ats_ids_unique':True,'school_name_and_coordinate_missing':0,'school_points_inside_polygon_count':600,'outside_point_count':0,'source_record_timestamp':'2026-11-02T19:20:20.395Z'},'artifacts':['brooklyn_school_map/index.html','brooklyn_school_map/server.py','brooklyn_school_map/README.md','brooklyn_school_map/data/neighborhoods.geojson','brooklyn_school_map/data/schools.geojson','brooklyn_school_map/data/coverage.json'],'completed_operations':['Inspected source GeoPackage layer names, schemas, counts, geometry types, extents, and CRS','Validated key identifiers/fields and spatially joined all school points to neighborhood polygons','Generated web-ready GeoJSON and coverage metadata','Implemented interactive Leaflet map and local read-only JSON/GeoJSON GET service'],'unresolved_assumptions':['No authoritative data-vintage field was supplied for school points; source timestamp for polygons is a record metadata timestamp, not asserted observation date.','Leaflet JavaScript/CSS and OpenStreetMap base tiles are external CDN/network dependencies; no offline basemap assets included.','Supplied school inventory completeness/currentness is unknown.'],'validation_gates':{'source_feature_counts_checked':True,'crs_and_extent_checked':True,'expected_point_polygon_assignment_checked':True,'api_and_browser_endpoints_smoke_test_pending':True},'next_action':'Run local server smoke tests for GET endpoints and verify mutation methods return 405.'}
(out/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('created',[(p.name,p.stat().st_size) for p in out.iterdir() if p.is_file()])