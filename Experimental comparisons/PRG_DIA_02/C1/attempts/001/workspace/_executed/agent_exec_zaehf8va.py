import os, subprocess,sys
w=os.environ['AGENT_WORKSPACE']
r=subprocess.run([sys.executable,os.path.join(w,'king_elevation.py')],capture_output=True,text=True,timeout=180)
print(r.returncode,r.stdout,r.stderr[:3000])
if r.returncode==0:
 import json
 d=json.load(open(os.path.join(w,'king_elevation_summary.json')))
 print(json.dumps(d['estimate'],indent=2)); print('audit pass',d['geographic_validity_audit']['independent_geographic_check_passed'])
 print('files',[(f,os.path.getsize(os.path.join(w,f))) for f in ['king_elevation.py','king_elevation_summary.json','elevation_audit.md']])