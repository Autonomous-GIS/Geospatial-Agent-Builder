import geopandas as gpd, os, json, subprocess, sys, time, urllib.request, urllib.error, socket, zipfile
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE'])/'brooklyn_school_map'
nta=gpd.read_file(r/'nta_brooklyn.gpkg'); sch=gpd.read_file(r/'schools_brooklyn.gpkg')
print('geometry valid polygons',int(nta.geometry.is_valid.sum()),'/',len(nta),'invalid point geometries',int((~sch.geometry.is_valid).sum()))
print('coords mismatch max',float((sch.geometry.x-sch.Longitude).abs().max()),float((sch.geometry.y-sch.Latitude).abs().max()))
# Check generated public outputs and archive correspondence
for fn,expected in [('neighborhoods.geojson',69),('schools.geojson',600)]:
 d=json.loads((out/'data'/fn).read_text()); print(fn,len(d['features']), 'expected',expected, 'all geometry?',all(x.get('geometry') for x in d['features']))
with zipfile.ZipFile(Path(os.environ['AGENT_WORKSPACE'])/'brooklyn_school_map.zip') as z:
 print('zip includes',len(z.namelist()),'required',all(x in z.namelist() for x in ['brooklyn_school_map/server.py','brooklyn_school_map/index.html','brooklyn_school_map/data/schools.geojson']))
# smoke test patched service
s=socket.socket();s.bind(('127.0.0.1',0));port=s.getsockname()[1];s.close(); p=subprocess.Popen([sys.executable,str(out/'server.py'),'--port',str(port)],cwd=out,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
 for _ in range(40):
  try:
   with urllib.request.urlopen(f'http://127.0.0.1:{port}/api/neighborhoods.geojson') as resp:
    print('geojson api',resp.status,resp.headers.get('Content-Type'),len(json.load(resp)['features']))
   break
  except Exception: time.sleep(.1)
 req=urllib.request.Request(f'http://127.0.0.1:{port}/api/schools.geojson',data=b'{}',method='POST')
 try: urllib.request.urlopen(req)
 except urllib.error.HTTPError as e: print('POST status',e.code)
finally: p.terminate();p.wait(timeout=5)