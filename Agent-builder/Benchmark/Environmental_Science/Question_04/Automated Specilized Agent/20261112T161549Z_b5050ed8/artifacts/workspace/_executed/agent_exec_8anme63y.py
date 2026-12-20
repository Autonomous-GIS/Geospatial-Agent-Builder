import os, rasterio, numpy as np, geopandas as gpd
from pathlib import Path
from scipy.spatial import cKDTree
base=Path(os.environ['AGENT_DATA_DIR']); fa=base/'epa_2024_idw_8_neighbors.tif'; fb=base/'epa_2024_screening_candidate_b.tif'
g=gpd.read_file(base/'epa_2024_training_sites.gpkg').to_crs('EPSG:5070')
with rasterio.open(fa) as ds:
 a=ds.read(1,masked=True).filled(np.nan); tr=ds.transform
with rasterio.open(fb) as ds:
 b=ds.read(1,masked=True).filled(np.nan)
r,c=np.where(np.isfinite(a)&np.isfinite(b)); xy=np.column_stack([tr.c+(c+.5)*tr.a,tr.f+(r+.5)*tr.e])
obs=np.column_stack([g.geometry.x,g.geometry.y]); z=g.pm25_ug_m3.values
for k in (4,8):
 dist,idx=cKDTree(obs).query(xy,k=k)
 w=1/np.maximum(dist,1e-12)**2
 pred=(w*z[idx]).sum(axis=1)/w.sum(axis=1)
 ras_a=a[r,c]; ras_b=b[r,c]
 print('k',k,'versus IDW8',np.quantile(pred-ras_a,[0,.05,.5,.95,1]),'MAE IDW8',np.mean(abs(pred-ras_a)),'RMSE IDW8',np.sqrt(np.mean((pred-ras_a)**2)))
 print('k',k,'versus Candidate B',np.quantile(pred-ras_b,[0,.05,.5,.95,1]),'MAE B',np.mean(abs(pred-ras_b)),'RMSE B',np.sqrt(np.mean((pred-ras_b)**2)))
print('files', sorted(x.name for x in base.iterdir()))