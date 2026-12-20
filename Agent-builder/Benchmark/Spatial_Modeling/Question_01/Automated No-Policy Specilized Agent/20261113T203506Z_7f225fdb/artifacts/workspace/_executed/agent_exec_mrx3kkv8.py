from pathlib import Path
import os, geopandas as gpd, pandas as pd, json, numpy as np
W=Path(os.environ['AGENT_WORKSPACE'])
for f in ['pm25_2024_unsampled_estimates.gpkg','pm25_2024_unsampled_estimates.csv','skill_task_state.json']:
 p=W/f; print(f,p.exists(),p.stat().st_size if p.exists() else None)
if (W/'pm25_2024_unsampled_estimates.gpkg').exists():
 x=gpd.read_file(W/'pm25_2024_unsampled_estimates.gpkg'); print('gpkg',len(x),x.crs,x.location_id.nunique(),x.pm25_2024_est_ug_m3.isna().sum(),x.columns.tolist())
if (W/'skill_task_state.json').exists():
 s=json.loads((W/'skill_task_state.json').read_text()); print('state selected',s['method_selected'],'ops',s['completed_operations'])