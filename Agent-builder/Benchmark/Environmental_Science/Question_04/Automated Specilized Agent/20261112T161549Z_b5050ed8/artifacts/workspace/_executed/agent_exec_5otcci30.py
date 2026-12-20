import os, rasterio, geopandas as gpd, numpy as np, pandas as pd
from pathlib import Path
from scipy.spatial.distance import cdist
base=Path(os.environ['AGENT_DATA_DIR'])
g=gpd.read_file(base/'epa_2024_training_sites.gpkg').to_crs('EPSG:5070')
ras=[]
for f in ['epa_2024_idw_8_neighbors.tif','epa_2024_screening_candidate_b.tif']:
 with rasterio.open(base/f) as ds: ras.append(ds.read(1,masked=True).filled(np.nan))
a,b=ras; m=np.isfinite(a)&np.isfinite(b); d=b-a
print('joint pixels',m.sum(),'diff quantiles',np.percentile(d[m],[0,1,5,25,50,75,95,99,100]),'mean/std',np.nanmean(d),np.nanstd(d),'corr',np.corrcoef(a[m],b[m])[0,1])
# differences maps b-a by quartiles over row/col blocks
for rr in np.array_split(np.arange(a.shape[0]),4):
 for cc in np.array_split(np.arange(a.shape[1]),4):
  x=d[np.ix_(rr,cc)]; valid=np.isfinite(x)
  if valid.sum()>0: print((rr[0],cc[0]), round(np.nanmedian(x),2),round(np.nanmean(x),2), int(valid.sum()))
# samples sites at containing pixel + bilinear sample via rasterio sample
for f in ['epa_2024_idw_8_neighbors.tif','epa_2024_screening_candidate_b.tif']:
 with rasterio.open(base/f) as ds:
  pts=[(pt.x,pt.y) for pt in g.geometry]
  vals=np.array([v[0] for v in ds.sample(pts,masked=True)]).astype(float)
  vals[vals==-9999]=np.nan
  g[f.split('.')[0]]=vals
for col in g.columns[-2:]:
 diff=g[col]-g.pm25_ug_m3
 print('\n',col,'n',diff.notna().sum(),'bias',diff.mean(),'MAE',diff.abs().mean(),'RMSE',np.sqrt((diff**2).mean()),'quantiles',diff.quantile([0,.1,.5,.9,1]).to_dict())
print(g[['site_id','pm25_ug_m3','epa_2024_idw_8_neighbors','epa_2024_screening_candidate_b']].head(10).to_string(index=False))
# spatial area between grids by coarse cells
