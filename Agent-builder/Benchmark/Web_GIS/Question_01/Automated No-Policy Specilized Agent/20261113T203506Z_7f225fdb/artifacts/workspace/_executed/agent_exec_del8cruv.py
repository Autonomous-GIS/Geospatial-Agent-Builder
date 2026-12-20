import subprocess,time,urllib.request,json,os
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE'])
srv=subprocess.Popen(['python','-m','http.server','8766','--bind','127.0.0.1','--directory',str(W)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
 time.sleep(.3)
 for name in ['index.html','parks.geojson','schools.geojson','neighborhoods.geojson','README.md']:
  with urllib.request.urlopen('http://127.0.0.1:8766/'+name,timeout=4) as r:
   body=r.read()
   print(name,r.status,len(body))
finally:
 srv.terminate();srv.wait()
# update factual state
p=W/'skill_task_state.json';st=json.loads(p.read_text())
st['completed_operations'].append('Spatially cross-checked every school point against the supplied Brooklyn NTA polygon union (all 600 inside) and park polygons (all 628 intersect).')
st['validation_gates'].append('Served app and all data/README assets over a local HTTP server; each returned HTTP 200.')
st['unresolved'].append('No functional browser test: Firefox executable resolves to an uninstalled snap; no Chromium/Node/browser automation available.')
st['next_action']='User can run the documented local server and visually verify UI in a browser; replace external Leaflet/tiles if a fully offline app is required.'
p.write_text(json.dumps(st,indent=2))
print('task record updated')