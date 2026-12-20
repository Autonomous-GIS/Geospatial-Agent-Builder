import os,json,pandas as pd
W=os.environ['AGENT_WORKSPACE']
for f in ['skill_task_state.json','lancaster_effective_flood_zone_tract_summary.csv']:
 p=os.path.join(W,f); print(f,os.path.exists(p),os.path.getsize(p))
state=json.load(open(os.path.join(W,'skill_task_state.json')))
print(state['verified_results'])
df=pd.read_csv(os.path.join(W,'lancaster_effective_flood_zone_tract_summary.csv'))
print('rows',len(df),'sums',df[['tract_area_km2','A_area_km2','AE_area_km2','A_or_AE_area_km2']].sum().round(3).to_dict())
print('top',df[['GEOID','A_or_AE_area_km2','A_or_AE_pct_tract_area']].head(3).to_dict('records'))