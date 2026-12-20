import os,json
from pathlib import Path
import geopandas as gpd, pandas as pd, rasterio, numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
t=gpd.read_file(D/'epa_2024_training_sites.gpkg'); v=gpd.read_file(D/'epa_2024_withheld_sites.gpkg'); val=pd.read_csv(W/'withheld_site_validation.csv')
print('rowcounts',len(t),len(v),len(val),'ids-disjoint',set(t.site_id).isdisjoint(v.site_id),'null fields',v[['site_id','pm25_ug_m3']].isna().sum().to_dict())
print('geometries match attrs max degrees',max(max(abs(g.x-lon),abs(g.y-lat)) for g,lon,lat in zip(v.geometry,v.longitude,v.latitude)))
print('units metadata',pd.read_csv(D/'epa_2024_interpolation_methods.csv').iloc[1][['method','neighbors','power','training_site_count','withheld_site_count','units','support']].to_dict())
p=val.raster_prediction_ug_m3.to_numpy(); o=val.observed_ug_m3.to_numpy(); er=p-o
print('recalc',len(o),mean_absolute_error(o,p),mean_squared_error(o,p)**.5,er.mean(),r2_score(o,p), 'err max',abs(er).max())
print('files', (W/'withheld_site_validation.csv').exists(), (W/'skill_task_state.json').exists())
