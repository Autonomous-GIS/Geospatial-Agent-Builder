import os,pathlib,pandas as pd,json
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); d=pd.read_csv(w/'hospital_road_context.csv',dtype={'hospital_id':str})
assert len(d)==27 and d.hospital_id.nunique()==27 and d.hospital_id.str.len().min()==10
assert d[['1km_road_km','5km_road_km','1km_road_km_per_km2','5km_road_km_per_km2']].notna().all().all()
assert (d.road_km_delta_5km_minus_1km>=-1e-8).all()
print('FINAL QA OK; output rows',len(d),'unique IDs',d.hospital_id.nunique(),'files')
for fn in ['hospital_road_context.csv','methods.md','calculate_road_context.py','road_context_qa.json','road_context_clip_checks.csv','road_context_duplicate_sensitivity.csv','road_context_diagnostic.png','skill_task_state.json']:
 p=w/fn; print(fn,p.stat().st_size)
