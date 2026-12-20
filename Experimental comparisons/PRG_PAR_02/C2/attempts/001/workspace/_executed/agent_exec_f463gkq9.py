import os,subprocess,pathlib,sys,json,rasterio
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run([sys.executable,str(ws/'align_study_rasters.py')],capture_output=True,text=True)
print('exit',r.returncode,'stderr',r.stderr[-1000:]); print(r.stdout[-900:])
if r.returncode: raise SystemExit(1)
rep=json.load(open(ws/'grid_checks.json'))
print('validation',json.dumps(rep['validation'],indent=2))
