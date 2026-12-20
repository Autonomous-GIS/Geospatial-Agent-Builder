import os,pandas as pd,json,py_compile
W=os.environ['AGENT_WORKSPACE']; py_compile.compile(W+'/analysis.py',doraise=True)
df=pd.read_csv(W+'/results.csv',dtype={'geoid':str}); counties=df[df.record_type=='county']; tracts=df[df.record_type=='tract']; qc=json.load(open(W+'/analysis_qc.json'))
assert len(counties)==2 and len(tracts)==688 and len(df)==690
assert tracts.nearest_open_hospital_km.notna().all() and tracts.nearest_open_hospital_km.ge(0).all()
assert set(counties.geoid)=={'53033','53053'}
assert counties[['road_km_per_km2','road_km_per_1000_population_2024']].notna().all().all()
note=open(W+'/decision_note.md').read(); print('note_words',len(note.split()),'rows',len(df),'tract distance range',tracts.nearest_open_hospital_km.min(),tracts.nearest_open_hospital_km.max(),'qc rows',qc['results_rows']); print('files:')
for f in ['results.csv','decision_note.md','analysis.py','analysis_qc.json','skill_task_state.json']:
 print(f,os.path.getsize(W+'/'+f))