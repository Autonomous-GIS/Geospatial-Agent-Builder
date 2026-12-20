import os, rasterio, numpy as np, geopandas as gpd, pandas as pd
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
with rasterio.open(base/'epa_2024_idw_8_neighbors.tif') as dsa, rasterio.open(base/'epa_2024_screening_candidate_b.tif') as dsb:
 a=dsa.read(1,masked=True).filled(np.nan); b=dsb.read(1,masked=True).filled(np.nan); tr=dsa.transform
valid=np.isfinite(a)&np.isfinite(b); diff=np.round(b-a,5)
cols=np.where(valid, diff, np.nan)
counts=[]
for j in range(a.shape[1]):
 v=diff[:,j][valid[:,j]]
 if len(v): counts.append((j,len(v),np.unique(v,return_counts=True)))
print('per-column first, last nonzero; columns where mixed')
for j,n,u in counts:
 if np.any(u[0]!=0) and np.any(u[0]!=2): print(j,n,u)
print('first all +2 col',next((j for j,n,u in counts if len(u[0])==1 and u[0][0]==2),None))
print('first any+2',next((j for j,n,u in counts if np.any(u[0]==2)),None))
for j in range(120,170):
 v=diff[:,j][valid[:,j]]
 if len(v) and np.any(v==2): print(j, 'cells',len(v),'plus2',sum(v==2),'xcenter',tr.c+(j+.5)*tr.a)
# topology of changed pixels
changed=valid & (np.abs(diff-2)<1e-4)
ys,xs=np.where(changed)
print('changed cells',len(xs),'fraction',len(xs)/valid.sum(),'bbox rowscols',(ys.min(),ys.max(),xs.min(),xs.max()),'x range',tr.c+(xs.min()+.5)*tr.a,tr.c+(xs.max()+.5)*tr.a,'y range',tr.f+(ys.max()+.5)*tr.e,tr.f+(ys.min()+.5)*tr.e,'km2',len(xs)*abs(tr.a*tr.e)/1e6)
# connected component count in changed pixels
from scipy.ndimage import label
lab,n=label(changed)
print('components 8-neighbor',n, sorted(np.bincount(lab.ravel())[1:],reverse=True)[:10])
# monitor values at pixels, assignments and exact diff
sites=gpd.read_file(base/'epa_2024_training_sites.gpkg').to_crs('EPSG:5070')
with rasterio.open(base/'epa_2024_idw_8_neighbors.tif') as ds:
 for f in ['epa_2024_idw_8_neighbors.tif','epa_2024_screening_candidate_b.tif']:
  with rasterio.open(base/f) as src:
   vs=[]
   for pt in sites.geometry:
    v=next(src.sample([(pt.x,pt.y)],masked=True))[0]
    vs.append(np.nan if np.ma.is_masked(v) else float(v))
   sites[f]=vs
mask=sites['epa_2024_idw_8_neighbors.tif'].notna()
site_diff=sites.loc[mask,'epa_2024_screening_candidate_b.tif']-sites.loc[mask,'epa_2024_idw_8_neighbors.tif']
print('site diff counts rounded',site_diff.round(4).value_counts().sort_index().to_dict(), 'monitor sample count',mask.sum())
print('site diff ranges geographically by longitude')
for name,cond in [('west',sites.longitude<-77),('middle',(sites.longitude>=-77)&(sites.longitude<-75)),('east',sites.longitude>=-75)]:
 ss=sites[mask&cond]
 print(name,len(ss),ss.longitude.min() if len(ss) else '',ss.longitude.max() if len(ss) else '',(ss['epa_2024_screening_candidate_b.tif']-ss['epa_2024_idw_8_neighbors.tif']).describe().to_dict() if len(ss) else '')
