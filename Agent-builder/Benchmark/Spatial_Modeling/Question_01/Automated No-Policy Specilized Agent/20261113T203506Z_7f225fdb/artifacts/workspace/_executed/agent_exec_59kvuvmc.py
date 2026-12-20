from pathlib import Path
import os, geopandas as gpd, sqlite3, json, pandas as pd, numpy as np
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
for name in ['pm25_2024_eligible_monitors.gpkg','pm25_unsampled_locations.gpkg','pm25_2024_unsampled_estimates.gpkg']:
 p=(D/name) if name in ['pm25_2024_eligible_monitors.gpkg','pm25_unsampled_locations.gpkg'] else W/name
 con=sqlite3.connect(p); tables=pd.read_sql_query("select name, sql from sqlite_master where type='table' and name like 'gpkg_%'",con)
 print('\n',name,'bytes',p.stat().st_size); print(tables[['name']].to_string(index=False))
 try:
  print(pd.read_sql_query('select * from gpkg_contents',con).to_string(index=False))
 except Exception as e: print(e)
 con.close()
mon=gpd.read_file(D/'pm25_2024_eligible_monitors.gpkg'); target=gpd.read_file(D/'pm25_unsampled_locations.gpkg'); pred=gpd.read_file(W/'pm25_2024_unsampled_estimates.gpkg')
print('\nMonitor sample:',mon[['site_id','pm25_ug_m3']].head(3).to_dict('records'))
print('Metadata absent? file only fields',mon.columns.tolist())
print('output rows',len(pred),'unique IDs',pred.location_id.nunique(),'null vals',pred.pm25_2024_est_ug_m3.isna().sum(),'geometry equal target',pred.geometry.equals(target.geometry),'ID order equal',pred.location_id.tolist()==target.location_id.tolist())
print('Observed min/max',mon.pm25_ug_m3.min(),mon.pm25_ug_m3.max(),'pred min/max',pred.pm25_2024_est_ug_m3.min(),pred.pm25_2024_est_ug_m3.max())
print('nearest distance min/max',pred.nearest_monitor_km.min(),pred.nearest_monitor_km.max())