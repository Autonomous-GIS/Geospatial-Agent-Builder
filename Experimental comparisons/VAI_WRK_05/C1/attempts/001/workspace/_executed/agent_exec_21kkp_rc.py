import os,pathlib,json,pandas as pd, subprocess,sys
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); r=pathlib.Path(os.environ['AGENT_DATA_DIR'])
for f in ['results.csv','decision_note.md','analysis.py','qa_summary.json','skill_task_state.json']:
 p=w/f; print(f, p.exists(),p.stat().st_size if p.exists() else None)
res=pd.read_csv(w/'results.csv'); print('csv rows/cols',res.shape); print(res[['county','road_centerline_km_clipped','road_km_per_1000_residents_2024','road_km_per_100_km2','nearest_open_hospital_km_tract_median','nearest_open_hospital_km_tract_p90','nearest_open_hospital_km_tract_max','tract_pct_over_10km']].to_string(index=False))
note=(w/'decision_note.md').read_text(); print('note words',len(note.split()))
qa=json.loads((w/'qa_summary.json').read_text()); print('QA validations',qa['validations']); print('facilities',qa['hospital_records_open_national'],qa['hospital_records_open_valid_coordinates_national'],qa['nearest_hospital_states']);print('tract QA',qa['tracts']); print('roads',qa['roads'])
# rerun exact script and confirm successful reproducibility
p=subprocess.run([sys.executable,str(w/'analysis.py')],capture_output=True,text=True,timeout=300); print('rerun exit',p.returncode,'stderr',p.stderr[-500:]); print(p.stdout[-400:])