import os, subprocess, pandas as pd, json, numpy as np
w=os.environ['AGENT_WORKSPACE']; d=os.environ['AGENT_DATA_DIR']
for f in ['results.csv','decision_note.md','analysis.py','skill_task_state.json']:
 p=os.path.join(w,f); print(f,os.path.exists(p),os.path.getsize(p) if os.path.exists(p) else None)
note=open(os.path.join(w,'decision_note.md')).read(); print('note words',len(note.split()))
x=pd.read_csv(os.path.join(w,'results.csv'),dtype={'GEOID':str})
print('rows',len(x),'unique ids',x.GEOID.nunique(),'poverty valid',x.poverty_rate_pct.notna().sum(),'density nulls',x.filter(like='density').isna().sum().to_dict())
print('missing rate row',x.loc[x.poverty_rate_pct.isna(),['GEOID','poverty_universe_est','below_poverty_est']].to_dict('records'))
# Independent recompute of stated associations from saved output
for col in ['road_density_within_tract_km_per_km2','road_density_1km_buffer_km_per_km2','road_density_5km_buffer_km_per_km2']:
 print(col,round(x[['poverty_rate_pct',col]].dropna().corr(method='pearson').iloc[0,1],6),round(x[['poverty_rate_pct',col]].dropna().corr(method='spearman').iloc[0,1],6))
