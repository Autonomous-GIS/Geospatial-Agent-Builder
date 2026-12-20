import os,subprocess,sys,pathlib,json,pandas as pd
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); r=subprocess.run([sys.executable,w/'analysis.py'],capture_output=True,text=True,timeout=180)
print('exit',r.returncode,'stderr',r.stderr[-1500:]);
d=json.loads((w/'analysis_diagnostics.json').read_text());print('invalid',d['local_invalid_geometry_count'],'local n',d['road_subset_bbox_records'],'geodesic',d['geodesic_projection_sample']);print('rows',len(pd.read_csv(w/'results.csv')),'note words',len((w/'decision_note.md').read_text().split()))
