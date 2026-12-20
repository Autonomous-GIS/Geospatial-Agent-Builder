import subprocess, os, pathlib, pandas as pd, geopandas as gpd, json
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=subprocess.run(['python',str(ws/'analysis.py')],capture_output=True,text=True); print(p.returncode,p.stdout,p.stderr[:1000])
a=pd.read_csv(ws/'audit.csv'); g=gpd.read_file(ws/'facilities.gpkg'); n=(ws/'decision_note.md').read_text(); print('roundtrip',len(g),g.crs,'types',g.geom_type.value_counts().to_dict(),'audit rows',len(a),'included',int(a.included.sum()),'staff null',int(g.staff_missing.sum()),'trauma missing',int(g.trauma_missing.sum()),'note words',len(n.split()))
statep=ws/'skill_task_state.json'; st=json.loads(statep.read_text()); st['completed_operations'].append('Added explicit staff/trauma missingness flags to audit and output layer; reran deterministic export and round-trip QA.')
st['key_results']['selected_staff_missing']=27; st['key_results']['selected_trauma_populated']=int((~g.trauma_missing).sum())
st['validation_gates']['attributes']='PASS selected rows have OPEN status and positive, nonmissing beds; raw attributes retained; staff missing on all 27 and trauma populated on 3 are exposed.'
st['visual_review']='Not performed; no map render/visual record review.'
statep.write_text(json.dumps(st,indent=2))