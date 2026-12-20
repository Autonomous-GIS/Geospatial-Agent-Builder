from pathlib import Path
import os,pandas as pd,numpy as np,json
w=Path(os.environ['AGENT_WORKSPACE'])
x=pd.read_csv(w/'centre_poverty_estimates.csv')
print('csv rows',len(x),'unique tract keys',x[x.area_level.eq('Census tract')].GEOID.nunique(),'aggregate rows',sum(x.area_level.eq('County aggregate')))
print('null poverty rates',x.poverty_universe_rate_pct.isna().sum(),'sum counts',x[x.area_level.eq('County aggregate')][['below_poverty_est','total_population_est','poverty_universe_est']].iloc[0].to_dict())
print('county displayed',x[x.area_level.eq('County aggregate')][['total_population_rate_pct','poverty_universe_rate_pct']].iloc[0].to_dict())
print('files',[(p.name,p.stat().st_size) for p in [w/'centre_poverty_estimates.csv',w/'denominator_note.md',w/'skill_task_state.json']])
print('note opening', (w/'denominator_note.md').read_text()[:450])
