import os, geopandas as gpd, pandas as pd, numpy as np, rasterio
from rasterio.warp import transform
D=os.environ['AGENT_DATA_DIR']
allm=gpd.read_file(os.path.join(D,'pm25_2024_eligible_monitors.gpkg'))
tr=gpd.read_file(os.path.join(D,'epa_2024_training_sites.gpkg'))
print('site prefix counts',allm.site_id.astype(str).str[:2].value_counts().to_dict())
print('all summary',allm.pm25_ug_m3.describe(percentiles=[.1,.25,.5,.75,.9]).to_dict())
print('counts states / summary')
allm['prefix']=allm.site_id.astype(str).str[:2]
print(allm.groupby('prefix').pm25_ug_m3.agg(['count','mean','median','min','max']).round(3).to_string())
# Training vs holdout membership
held=allm[~allm.site_id.isin(tr.site_id)].copy()
print('train',len(tr),'held',len(held),'train stats',tr.pm25_ug_m3.mean(),tr.pm25_ug_m3.median())
print('held stats',held.pm25_ug_m3.describe().to_dict())
with rasterio.open(os.path.join(D,'epa_2024_idw_8_neighbors.tif')) as r:
 xs,ys=transform('EPSG:4326',r.crs,held.longitude.tolist(),held.latitude.tolist())
 vals=[]; inside=[]
 for x,y in zip(xs,ys):
  row,col=r.index(x,y)
  ok=0<=row<r.height and 0<=col<r.width
  v=r.read(1,window=((row,row+1),(col,col+1)))[0,0] if ok else np.nan
  vals.append(np.nan if (not ok or v==r.nodata) else float(v)); inside.append(ok)
held['pred']=vals
print('held inside',sum(inside),'valid',held.pred.notna().sum())
valid=held.dropna(subset=['pred']); e=valid.pred-valid.pm25_ug_m3
print('validation n',len(valid),'bias pred-observed',e.mean(),'MAE',abs(e).mean(),'RMSE',np.sqrt((e**2).mean()),'r',valid[['pm25_ug_m3','pred']].corr().iloc[0,1])
print(valid[['site_id','prefix','pm25_ug_m3','pred']].assign(err=e.values).to_string(index=False))