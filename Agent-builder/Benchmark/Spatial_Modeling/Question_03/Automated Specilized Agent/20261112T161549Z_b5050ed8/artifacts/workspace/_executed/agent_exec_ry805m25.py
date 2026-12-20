import os, pandas as pd, json, geopandas as gpd, numpy as np
w=os.environ['AGENT_WORKSPACE']; d=os.environ['AGENT_DATA_DIR']
for f in ['pm25_2024_screening_map.png','pm25_2024_screening_estimates.csv','pm25_2024_screening_validation.csv','skill_task_state.json']:
 p=os.path.join(w,f); print(f,os.path.exists(p),os.path.getsize(p) if os.path.exists(p) else None)
a=pd.read_csv(os.path.join(w,'pm25_2024_screening_estimates.csv'))
v=pd.read_csv(os.path.join(w,'pm25_2024_screening_validation.csv'))
print('estimate shape',a.shape,'missing',a.isna().sum().to_dict())
print('summary',a.estimated_pm25_ug_m3.agg(['min','median','mean','max']).to_dict())
print('top 3',a.nlargest(3,'estimated_pm25_ug_m3')[['location_id','latitude','longitude','estimated_pm25_ug_m3','nearest_monitor_distance_km']].to_dict(orient='records'))
print('validation',v.to_dict(orient='records'))
print('state keys',json.load(open(os.path.join(w,'skill_task_state.json'))).keys())
# source summary
m=gpd.read_file(os.path.join(d,'pm25_2024_eligible_monitors.gpkg'));g=gpd.read_file(os.path.join(d,'pm25_screen_grid.gpkg'))
print('source',len(m),m.columns.tolist(),m.pm25_ug_m3.min(),m.pm25_ug_m3.max(),len(g),g.columns.tolist(),str(m.crs),str(g.crs))