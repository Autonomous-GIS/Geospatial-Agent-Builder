import os,json
from pathlib import Path
import pandas as pd, geopandas as gpd, rasterio, numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
tr=gpd.read_file(d/'epa_2024_training_sites.gpkg'); te=gpd.read_file(d/'epa_2024_withheld_sites.gpkg'); v=pd.read_csv(w/'withheld_site_validation.csv'); meta=pd.read_csv(d/'epa_2024_interpolation_methods.csv')
with rasterio.open(d/'epa_2024_idw_8_neighbors.tif') as r:
 vals=np.array([a[0] for a in r.sample(list(zip(te.to_crs(r.crs).geometry.x,te.to_crs(r.crs).geometry.y)))])
 print('raster metadata: CRS',r.crs,'dims',r.width,r.height,'resolution',r.res,'nodata',r.nodata,'valid heldout',int((vals!=r.nodata).sum()))
print('counts',len(tr),len(te),'IDs unique/disjoint',tr.site_id.is_unique,te.site_id.is_unique,len(set(tr.site_id)&set(te.site_id))==0)
print('metadata row',meta[meta.surface=='epa_2024_idw_8_neighbors.tif'].to_dict('records')[0])
y=te.pm25_ug_m3.to_numpy(); pred=vals; e=pred-y
print('independent metric check',{'bias':float(e.mean()),'MAE':float(mean_absolute_error(y,pred)),'RMSE':float(np.sqrt(mean_squared_error(y,pred))),'R2':float(r2_score(y,pred)),'over':int((e>0).sum()),'under':int((e<0).sum())})
print('CSV rows',len(v),'prediction max diff',float(np.max(np.abs(v.predicted_ug_m3.to_numpy()-vals))),'CSV artifact exists', (w/'withheld_site_validation.csv').exists(),'map exists',(w/'pm25_withheld_coverage.png').exists())
print('support range',float(te.pm25_ug_m3.min()),float(te.pm25_ug_m3.max()),'train range',float(tr.pm25_ug_m3.min()),float(tr.pm25_ug_m3.max()))
