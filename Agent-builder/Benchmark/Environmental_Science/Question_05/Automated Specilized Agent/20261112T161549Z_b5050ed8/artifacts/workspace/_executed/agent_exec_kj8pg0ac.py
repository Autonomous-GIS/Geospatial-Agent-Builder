import os, json
from pathlib import Path
import geopandas as gpd, rasterio, numpy as np, pandas as pd
from shapely.geometry import Point
from scipy.spatial import cKDTree
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from scipy.stats import pearsonr, spearmanr
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
tr=gpd.read_file(d/'epa_2024_training_sites.gpkg'); te=gpd.read_file(d/'epa_2024_withheld_sites.gpkg')
print('IDs unique',tr.site_id.is_unique,te.site_id.is_unique,'overlap',set(tr.site_id)&set(te.site_id))
print('obs stats train',tr.pm25_ug_m3.describe().to_dict())
print('obs stats test',te.pm25_ug_m3.describe().to_dict())
# projected coordinates; spatial distances in km
trp=tr.to_crs(5070); tep=te.to_crs(5070)
tree=cKDTree(np.c_[trp.geometry.x,trp.geometry.y]); distances, idx=tree.query(np.c_[tep.geometry.x,tep.geometry.y],k=1)
hull=trp.unary_union.convex_hull
inside=np.array([hull.covers(p) for p in tep.geometry]); boundary_km=np.array([hull.boundary.distance(p)/1000 for p in tep.geometry])
# sample pixel of raster (point-in-cell) using rasterio.sample
rp=d/'epa_2024_idw_8_neighbors.tif'
with rasterio.open(rp) as ds:
 coords=[(p.x,p.y) for p in tep.to_crs(ds.crs).geometry]
 vals=np.array([v[0] for v in ds.sample(coords)])
 nodata=ds.nodata; valid=(vals!=nodata)&np.isfinite(vals)
print('raster val',vals,'valid',valid.sum(),'nodata',nodata)
obs=te.pm25_ug_m3.to_numpy(); pred=vals
res=pred-obs # positive overprediction
print('metrics all/extracted',len(obs), 'bias',np.mean(res), 'MAE',mean_absolute_error(obs,pred),'RMSE',mean_squared_error(obs,pred)**.5,'medianAE',np.median(np.abs(res)),'R2',r2_score(obs,pred),'Pearson',pearsonr(obs,pred),'Spearman',spearmanr(obs,pred))
# baseline average from training
base=np.repeat(tr.pm25_ug_m3.mean(),len(obs))
print('training-mean baseline', 'bias',np.mean(base-obs),'MAE',mean_absolute_error(obs,base),'RMSE',mean_squared_error(obs,base)**.5,'R2',r2_score(obs,base))
print('nearest train d km stats',pd.Series(distances/1000).describe().to_dict(),'inside hull',inside.sum(),'boundary d (signed not) stats',pd.Series(boundary_km).describe().to_dict())
# put together site details
out=te[['site_id','pm25_ug_m3']].copy();out=out.rename(columns={'pm25_ug_m3':'observed_ug_m3'});out['predicted_ug_m3']=pred;out['residual_pred_minus_obs']=res;out['abs_error']=np.abs(res);out['nearest_training_km']=distances/1000;out['inside_training_convex_hull']=inside;out['nearest_training_site_id']=tr.iloc[idx].site_id.to_numpy();out['raster_cell_valid']=valid
out.to_csv(w/'withheld_site_validation.csv',index=False)
print(out.sort_values('abs_error',ascending=False).to_string(index=False))
print('by nearest distance quartile?',np.quantile(distances/1000,[0,.25,.5,.75,1]))
# residual association with nearest train distance
print('error-distance correlations',pearsonr(distances/1000,np.abs(res)),spearmanr(distances/1000,np.abs(res)))
# report raster and points coverage among hull and near training
