from pathlib import Path
import os,json,threading,http.server,socketserver,urllib.request,zipfile
W=Path(os.environ['AGENT_WORKSPACE'])
class Q(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
handler=lambda *a,**k:Q(*a,directory=str(W),**k)
s=socketserver.TCPServer(('127.0.0.1',0),handler);threading.Thread(target=s.serve_forever,daemon=True).start();port=s.server_address[1]
files=['index.html','parks.geojson','schools.geojson','neighborhoods.geojson','park_nta_membership.json','school_nta_membership.json','nta_label_points.json'];obs=[]
for f in files:
 with urllib.request.urlopen(f'http://127.0.0.1:{port}/{f}') as r:
  b=r.read();obs.append({'file':f,'status':r.status,'bytes':len(b)});assert r.status==200
s.shutdown()
rp=W/'evaluation_report.json';r=json.loads(rp.read_text());r['delivery_checks']['static_http']=obs;rp.write_text(json.dumps(r,indent=2))
include=files+['README_explorer.md','evaluation_report.json'];zp=W/'brooklyn_park_school_explorer.zip'
with zipfile.ZipFile(zp,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for f in include:z.write(W/f,arcname=f)
(W/'_harness_tmp.js').unlink(missing_ok=True)
sp=W/'skill_task_state.json';st=json.loads(sp.read_text());st['verified_evidence'] += ['Mock-DOM/canvas execution of the current explorer successfully loaded all layers; validated counts for all 69 neighborhood filters against membership indexes, zero/zero selection for Green-Wood Cemetery (BK0771), Greenpoint and Williamsburg counts, search, and selected school detail.','Final local HTTP check returned 200 for the current app and all six data/index files. Source record timestamps and missing park address/acquisition-date counts documented.']
st['completed_operations'] += ['Fixed FeatureCollection loading by unpacking the GeoJSON features arrays; re-executed full data and all-NTA filter paths in a mocked DOM/canvas harness.']
st['unresolved_assumptions']=['Actual browser rendering, interaction latency/performance, responsive visual review and assistive technology/user testing remain unverified; mocked DOM/canvas execution validates code paths but is not a browser benchmark.']
st['validation_gates']=['PASS: source feature/attribute/geometry round-trip, identity, CRS and coordinate checks','PASS: full dataset included and membership joins reconciled; filter counts checked for all 69 Brooklyn NTAs','PASS: mock runtime for data loading, search, record details and zero-match handling; JavaScript syntax and static HTTP delivery','PARTIAL: real-browser canvas rendering, performance and accessibility/user testing unavailable']
st['next_action']='Deliver local explorer bundle with explicit real-browser validation limitation.';sp.write_text(json.dumps(st,indent=2))
with zipfile.ZipFile(zp) as z: assert z.testzip() is None
print('final HTTP',obs,'zip',zp.stat().st_size,'report mock',r['delivery_checks']['mock_runtime']['all_neighborhood_views'])