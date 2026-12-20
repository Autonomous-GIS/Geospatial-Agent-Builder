import geopandas as gpd,pandas as pd,numpy as np,os
from pathlib import Path
from pyproj import Geod, Transformer
from scipy.spatial.distance import cdist
r=Path(os.environ['AGENT_DATA_DIR']); t=gpd.read_file(r/'tracts_az.gpkg'); h=pd.read_csv(r/'hospitals.csv');
openh=h[h.status.eq('OPEN')].copy().reset_index(drop=True)
print('open states',openh.state.value_counts().to_dict())
# nearest geod all candidates for tract internal points, and centroid; compare
geod=Geod(ellps='WGS84')
lon=t.INTPTLON.astype(float).to_numpy(); lat=t.INTPTLAT.astype(float).to_numpy()
cl=t.geometry.centroid # warning in degrees centroid; transform equivalent area projection
cent=t.to_crs(5070).geometry.centroid.to_crs(4326)
clon=np.array([p.x for p in cent]); clat=np.array([p.y for p in cent])
hlon=openh.longitude.to_numpy(); hlat=openh.latitude.to_numpy()
def nearest(lon,lat):
 # direct pairwise geodesic rows
 d=np.empty((len(lon),len(h)))
 for i in range(len(lon)):
  _,_,d[i]=geod.inv(np.full(len(h),lon[i]),np.full(len(h),lat[i]),hlon,hlat)
 idx=d.argmin(axis=1)
 return idx,d[np.arange(len(lon)),idx],d
idx,d,dm=nearest(lon,lat); idxc,dc,dmc=nearest(clon,clat)
print('dist km p50 p95 max',np.percentile(d/1000,[0,50,95,99,100]))
print('centroid assignments changed',np.sum(idx!=idxc),'distance abs diff km p50,p95,max',np.percentile(np.abs(dc-d)/1000,[50,95,99,100]))
# Az only
ha=h[h.state.eq('AZ') & h.status.eq('OPEN')].reset_index(drop=True)
daz=np.empty((len(t),len(ha)))
for i in range(len(t)):
 _,_,daz[i]=geod.inv(np.full(len(ha),lon[i]),np.full(len(ha),lat[i]),ha.longitude.values,ha.latitude.values)
ia=daz.argmin(1)
print('assign all vs AZonly changed',sum(openh.iloc[idx].hospital_id.values!=ha.iloc[ia].hospital_id.values),'min distance diff',np.max(np.abs(daz.min(1)-d)))
# compare planar EPSG5070 straight line
tr=Transformer.from_crs(4326,5070,always_xy=True)
x,y=tr.transform(lon,lat); hx,hy=tr.transform(hlon,hlat)
dp=cdist(np.c_[x,y],np.c_[hx,hy]); ip=dp.argmin(1)
print('planar assignments changed',sum(ip!=idx),'distance discrepancy km p50/p95/max',np.percentile(np.abs(dp[np.arange(len(t)),ip]-d)/1000,[50,95,99,100]))
changed=np.where(ip!=idx)[0]
print('changed examples',[(t.iloc[i].GEOID,openh.iloc[idx[i]].hospital_id,openh.iloc[ip[i]].hospital_id,d[i]/1000,dp[i,ip[i]]/1000) for i in changed[:10]])
# state inconsistency coordinates
az= h[h.state.eq('AZ')]
print('AZ coordinate bounds',az.longitude.min(),az.longitude.max(),az.latitude.min(),az.latitude.max())
