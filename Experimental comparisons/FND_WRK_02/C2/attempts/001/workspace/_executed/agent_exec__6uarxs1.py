import os, json, pandas as pd, geopandas as gpd, numpy as np
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE'])
for n in ['tract_joint_screen.csv','tract_joint_screen.gpkg','methods.md','skill_task_state.json']:
 p=W/n; print(n, p.exists(), p.stat().st_size if p.exists() else None)
d=pd.read_csv(W/'tract_joint_screen.csv',dtype={'GEOID':str})
g=gpd.read_file(W/'tract_joint_screen.gpkg',layer='tract_joint_screen')
print('csv',d.shape, d.columns.tolist(), 'selected',int(d.joint_screen.sum()), 'missing poverty',d.poverty_rate_pct.isna().sum())
print('gpkg',g.shape,g.crs.to_epsg(),g.GEOID.nunique(),int(g.joint_screen.sum()),'same ids/flags',set(d.GEOID)==set(g.GEOID), bool((d.set_index('GEOID').joint_screen.sort_index()==g.set_index('GEOID').joint_screen.sort_index()).all()))
print('outlier',d.loc[d.poverty_rate_pct.isna(),['GEOID','poverty_universe_est','below_poverty_est','above_median_poverty','joint_screen','screen_status']].to_dict('records'))
print('selected sorted',d.loc[d.joint_screen,['GEOID','tract_name']].sort_values('GEOID').to_dict('records'))
print('methods tail', (W/'methods.md').read_text()[-700:])
print('state summary',json.loads((W/'skill_task_state.json').read_text())['validation_gates'])