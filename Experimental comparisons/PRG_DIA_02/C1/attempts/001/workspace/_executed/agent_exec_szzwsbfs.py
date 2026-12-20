import os,sys,subprocess,json
w=os.environ['AGENT_WORKSPACE']
r=subprocess.run([sys.executable,os.path.join(w,'king_elevation.py')],capture_output=True,text=True,timeout=180)
print('exit',r.returncode,'stderr',r.stderr.strip()[:500])
d=json.load(open(os.path.join(w,'king_elevation_summary.json')))
print('mean/count/check',d['estimate']['mean'],d['estimate']['valid_cell_count'],d['geographic_validity_audit']['independent_geographic_check_passed'])
print('versions',d['software_versions'])
for f in ['king_elevation.py','king_elevation_summary.json','elevation_audit.md']:
 print(f,os.path.getsize(os.path.join(w,f)))