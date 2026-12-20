import os, geopandas as gpd, pandas as pd, numpy as np, json
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
m=gpd.read_file(os.path.join(D,'pm25_2024_eligible_monitors.gpkg')); g=gpd.read_file(os.path.join(D,'pm25_screen_grid.gpkg'))
# exact geometry/coordinate duplicates and identity validity
print('monitor duplicate coordinates',int(m.geometry.duplicated().sum()),'grid duplicate coordinates',int(g.geometry.duplicated().sum()))
print('CRS',m.crs,g.crs,'fields',list(m.columns),list(g.columns))
# Load saved artifacts and independently recompute one prediction, direct formula
pred=pd.read_csv(os.path.join(W,'pm25_idw_predictions_by_setting.csv'))
gpkg=gpd.read_file(os.path.join(W,'pm25_idw_sensitivity.gpkg'),layer='grid_summary')
assert len(pred)==163*9 and pred.location_id.nunique()==163
assert len(gpkg)==163 and gpkg.location_id.is_unique
loc=gpkg.iloc[37]; pt=loc.geometry
lat1=np.radians(m.latitude.to_numpy()); lon1=np.radians(m.longitude.to_numpy()); lat2=np.radians(pt.y); lon2=np.radians(pt.x)
h=np.sin((lat1-lat2)/2)**2+np.cos(lat1)*np.cos(lat2)*np.sin((lon1-lon2)/2)**2
d=6371.0088*2*np.arcsin(np.sqrt(h)); ix=np.argsort(d)[:8]; w=1/d[ix]**2; direct=float(np.sum(w*m.pm25_ug_m3.to_numpy()[ix])/w.sum())
saved=float(loc.idw_p2_k8); long_saved=float(pred[(pred.location_id==loc.location_id)&(pred.setting=='idw_p2_k8')].pm25_pred_ug_m3.iloc[0])
print('artifact validation rows',len(pred),len(gpkg),'all IDs',set(pred.location_id)==set(gpkg.location_id))
print('independent one-point check',loc.location_id,'saved',saved,'long',long_saved,'direct',direct,'abs diff',abs(saved-direct))
print('pred range',float(pred.pm25_pred_ug_m3.min()),float(pred.pm25_pred_ug_m3.max()),'all within monitor range',bool((pred.pm25_pred_ug_m3.between(m.pm25_ug_m3.min(),m.pm25_ug_m3.max())).all()))
print('output existence',[(f,os.path.getsize(os.path.join(W,f))) for f in ['pm25_idw_sensitivity.gpkg','pm25_idw_predictions_by_setting.csv','pm25_idw_validation.csv','skill_task_state.json']])