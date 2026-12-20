import os,subprocess,sys,pathlib,json
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); r=subprocess.run([sys.executable,w/'analysis.py'],capture_output=True,text=True,timeout=180)
print('exit',r.returncode); print(r.stderr[-2000:]); print(r.stdout[-800:])
if r.returncode==0:
 d=json.loads((w/'analysis_diagnostics.json').read_text()); print('geodesic check',d['geodesic_projection_sample'],'synthetic',d['synthetic_check'])