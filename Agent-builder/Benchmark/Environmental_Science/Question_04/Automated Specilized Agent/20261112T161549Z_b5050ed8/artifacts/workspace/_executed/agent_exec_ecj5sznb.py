import os, rasterio, geopandas as gpd, numpy as np, pandas as pd
from pathlib import Path
from scipy.spatial import cKDTree
from scipy.spatial import ConvexHull
base=Path(os.environ['AGENT_DATA_DIR'])
g=gpd.read_file(base/'epa_2024_training_sites.gpkg').to_crs('EPSG:5070')
with rasterio.open(base/'epa_2024_idw_8_neighbors.tif') as ds:
 a=ds.read(1,masked=True).filled(np.nan); tr=ds.transform
 rows,cols=np.where(np.isfinite(a)); xs=tr.c+(cols+.5)*tr.a; ys=tr.f+(rows+.5)*tr.e
 pts=np.column_stack([xs,ys]); obs=np.column_stack([g.geometry.x,g.geometry.y]); z=g.pm25_ug_m3.to_numpy()
 dist,ii=cKDTree(obs).query(pts,k=8)
 w=1/np.maximum(dist,1e-12)**2
 pred=np.sum(w*z[ii],axis=1)/np.sum(w,axis=1)
 resid=pred-a[rows,cols]
 print('reconstruction max abs / MAE / median / p99',np.max(abs(resid)),np.mean(abs(resid)),np.median(abs(resid)),np.percentile(abs(resid),99))
 # hull mask cell centers check
 hull=ConvexHull(obs); eq=hull.equations; inside=np.all(pts@eq[:,:-1].T+eq[:,-1]<=1e-6,axis=1)
 print('hull valid counts',inside.sum(),len(inside),'outside valid',(~inside).sum())
 # IDs masked
 with rasterio.open(base/'epa_2024_idw_8_neighbors.tif') as src:
  sampled=[]
  for pt in g.geometry:
   v=next(src.sample([(pt.x,pt.y)],masked=True))[0]
   sampled.append(np.nan if np.ma.is_masked(v) else float(v))
 g['rast']=sampled
 print('outside/masked monitor IDs',g[g.rast.isna()][['site_id','latitude','longitude','pm25_ug_m3']].to_dict('records'))