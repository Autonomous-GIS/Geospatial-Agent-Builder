import os,pathlib,pandas as pd,json
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
for f in ['results.csv','decision_note.md','analysis.py','analysis_diagnostics.json','skill_task_state.json']:
 p=w/f; print(f,p.stat().st_size,'exists',p.exists())
df=pd.read_csv(w/'results.csv'); print(df[['hospital_id','road_length_km_500m','road_density_km_per_km2_500m','road_length_km_1000m','road_density_km_per_km2_1000m','rank_500m','rank_1000m','rank_change_1000m_minus_500m']].to_string(index=False)); print('types rank',df.rank_500m.dtype,df.rank_1000m.dtype)
print('note words',len((w/'decision_note.md').read_text().split()))
