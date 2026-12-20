import os, rasterio, numpy as np, geopandas as gpd, pandas as pd
from scipy.spatial import cKDTree
D=os.environ['AGENT_DATA_DIR']; pts=gpd.read_file(os.path.join(D,'epa_2024_training_sites.gpkg')).to_crs(5070)
coords=np.c_[pts.geometry.x,pts.geometry.y]; obs=pts.pm25_ug_m3.to_numpy(); n=len(obs)
tree=cKDTree(coords); dd,ii=tree.query(coords,k=n)
# LOO index zero is self; each competitor direct distances
for k in [4,8]:
 pred=[]
 for i in range(n):
  inds=ii[i,1:k+1]; ds=dd[i,1:k+1]
  w=1/np.maximum(ds,1e-10)**2
  pred.append(np.sum(w*obs[inds])/sum(w))
 e=np.array(pred)-obs
 print('LOO IDW',k,'n',n,'RMSE',np.sqrt(np.mean(e**2)),'MAE',np.mean(np.abs(e)),'bias',np.mean(e),'r',np.corrcoef(obs,pred)[0,1])
# site count represented in pixel and discrepancy at point pixel
with rasterio.open(os.path.join(D,'epa_2024_idw_8_neighbors.tif')) as r:
 a=r.read(1); positions=[r.index(x,y) for x,y in coords]; rr=np.array([x[0] for x in positions]); cc=np.array([x[1] for x in positions])
with rasterio.open(os.path.join(D,'epa_2024_screening_candidate_b.tif')) as r: b=r.read(1)
for name,v in [('IDW8 raster',a[rr,cc]),('candidate B',b[rr,cc])]:
 ok=(v!=-9999); e=v[ok]-obs[ok]
 print(name,'n in valid raster',ok.sum(),'RMSE',np.sqrt(np.mean(e**2)),'MAE',np.mean(abs(e)),'bias',np.mean(e))
diff=b[rr,cc]-a[rr,cc]
print('monitors on +2 region',np.count_nonzero(diff==2),'out of 63 valid')
print('monitor site diff counts',pd.Series(diff[diff!=-9999]).value_counts().to_dict())
# Summary records outside raster
print('outside raster sites',pts.loc[a[rr,cc]==-9999,['site_id','pm25_ug_m3']].to_string(index=False))