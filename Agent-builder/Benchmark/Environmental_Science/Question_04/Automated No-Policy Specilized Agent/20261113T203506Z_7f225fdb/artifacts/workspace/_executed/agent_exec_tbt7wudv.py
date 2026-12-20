import os, rasterio, geopandas as gpd, numpy as np
from scipy.spatial import cKDTree
D=os.environ['AGENT_DATA_DIR']; pts=gpd.read_file(os.path.join(D,'epa_2024_training_sites.gpkg')).to_crs(5070)
xy=np.c_[pts.geometry.x,pts.geometry.y]; y=pts.pm25_ug_m3.to_numpy(); n=len(y)
dd,ii=cKDTree(xy).query(xy,k=n)
with rasterio.open(os.path.join(D,'epa_2024_idw_8_neighbors.tif')) as r:
 arr=r.read(1); rc=[r.index(x,y0) for x,y0 in xy]; dmap=np.array([r.read(1)[r0,c0] for r0,c0 in rc]);
# regional category via sampled rasters
with rasterio.open(os.path.join(D,'epa_2024_screening_candidate_b.tif')) as r:
 bvals=np.array([r.read(1)[r0,c0] for r0,c0 in rc])
affected=np.isfinite(bvals)&(bvals!=-9999)&(np.abs(bvals-dmap)>1)
loo=[]
for i in range(n):
 inds=ii[i,1:9]; ds=dd[i,1:9]; w=1/ds**2
 loo.append(np.dot(w,y[inds])/w.sum())
loo=np.array(loo)
for label,m in [('all',np.ones(n,bool)),('candidate shifted',affected),('not shifted',~affected)]:
 e=loo[m]-y[m]
 print(label,'n',m.sum(),'IDW8 LOO rmse',np.sqrt(np.mean(e**2)),'mae',np.mean(abs(e)),'bias',np.mean(e),'RMSE if add +2',np.sqrt(np.mean((e+2)**2)))
