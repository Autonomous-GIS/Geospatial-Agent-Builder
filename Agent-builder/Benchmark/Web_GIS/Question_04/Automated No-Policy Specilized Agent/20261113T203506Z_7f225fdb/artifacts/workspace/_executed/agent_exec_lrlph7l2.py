import os,re,json
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); p=W/'corrected_local_explorer.html'; h=p.read_text()
h=h.replace('Drag to pan · wheel/pinch to zoom · select a point','Drag to pan · wheel to zoom · select a point')
old="canvas.addEventListener('pointerdown',e=>{drag=[e.clientX,e.clientY];canvas.setPointerCapture(e.pointerId);canvas.classList.add('dragging')});canvas.addEventListener('pointermove',e=>{if(drag){offset[0]+=e.clientX-drag[0];offset[1]+=e.clientY-drag[1];drag=[e.clientX,e.clientY];draw()}});canvas.addEventListener('pointerup',e=>{if(!drag)return;const moved=Math.hypot(e.clientX-drag[0],e.clientY-drag[1]);drag=null;canvas.classList.remove('dragging');if(moved>3)return;const r=canvas.getBoundingClientRect(),mx=e.clientX-r.left,my=e.clientY-r.top;let near=null,d=14;for(const f of features){let [x,y]=screen(f),dd=Math.hypot(x-mx,y-my);if(dd<d){d=dd;near=f}}if(near)showDetail(near)});"
new="canvas.addEventListener('pointerdown',e=>{drag={x:e.clientX,y:e.clientY,startX:e.clientX,startY:e.clientY,moved:false};canvas.setPointerCapture(e.pointerId);canvas.classList.add('dragging')});canvas.addEventListener('pointermove',e=>{if(drag){const dx=e.clientX-drag.x,dy=e.clientY-drag.y;offset[0]+=dx;offset[1]+=dy;if(Math.hypot(e.clientX-drag.startX,e.clientY-drag.startY)>4)drag.moved=true;drag.x=e.clientX;drag.y=e.clientY;draw()}});canvas.addEventListener('pointerup',e=>{if(!drag)return;const wasDrag=drag.moved||Math.hypot(e.clientX-drag.startX,e.clientY-drag.startY)>4;drag=null;canvas.classList.remove('dragging');if(wasDrag)return;const r=canvas.getBoundingClientRect(),mx=e.clientX-r.left,my=e.clientY-r.top;let near=null,d=14;for(const f of features){let [x,y]=screen(f),dd=Math.hypot(x-mx,y-my);if(dd<d){d=dd;near=f}}if(near)showDetail(near)});"
assert old in h
h=h.replace(old,new); p.write_text(h)
# machine validation of GeoJSON, source vs output, embedded JS feature literal, coord attributes, geometry validity
D=Path(os.environ['AGENT_DATA_DIR']); svc=json.load(open(D/'web_service_features.geojson'))['features']; mp=json.load(open(D/'web_map_features.geojson'))['features']; fc=json.load(open(W/'corrected_schools.geojson'))['features']
by={f['properties']['ATS']:f for f in fc}; assert len(svc)==120 and len(mp)==106 and len(by)==120
assert len({f['properties']['ATS'] for f in svc})==120 and len({f['properties']['ATS'] for f in mp})==106
for f in fc:
 assert f['geometry']['type']=='Point'
 x,y=f['geometry']['coordinates']; p0=f['properties']; assert abs(x-p0['Longitude'])<1e-8 and abs(y-p0['Latitude'])<1e-8
 # lon lat plausible range (not a CRS proof)
 assert -180<=x<=180 and -90<=y<=90
assert all(f['properties']['ATS'] in by and by[f['properties']['ATS']]==f for f in svc)
assert set(f['properties']['ATS'] for f in mp).issubset(by)
assert all(by[f['properties']['ATS']]==f for f in mp)
script=re.search(r'<script>(.*?)</script>',h,re.S).group(1)
embedded=re.search(r'const features=(\[.*?\]);\nfeatures\.forEach',script,re.S).group(1)
data=json.loads(embedded)
assert data==fc
assert not re.search(r'https?://',h)
print({'service':len(svc),'map':len(mp),'out':len(fc),'only_service':len(set(f['properties']['ATS'] for f in svc)-set(f['properties']['ATS'] for f in mp)),'embedded_matches_geojson':len(data),'all_coordinate_attrs_consistent':True,'external_urls':0,'html_bytes':p.stat().st_size})
