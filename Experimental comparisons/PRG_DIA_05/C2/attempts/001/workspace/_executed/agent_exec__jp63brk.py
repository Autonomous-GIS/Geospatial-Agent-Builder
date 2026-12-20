import geopandas as gpd,pandas as pd,numpy as np,os
from pathlib import Path
from pyproj import Geod,Transformer
from scipy.spatial.distance import cdist
r=Path(os.environ['AGENT_DATA_DIR']); t=gpd.read_file(r/'tracts_az.gpkg'); hs=pd.read_csv(r/'hospitals.csv'); oh=hs[hs.status.eq('OPEN')].reset_index(drop=True)
g=Geod(ellps='WGS84'); lon=t.INTPTLON.astype(float).to_numpy(); lat=t.INTPTLAT.astype(float).to_numpy()
cent=t.to_crs(5070).geometry.centroid.to_crs(4326); clon=np.array([p.x for p in cent]);clat=np.array([p.y for p in cent]); hlon=oh.longitude.to_numpy();hlat=oh.latitude.to_numpy()
def nearest(a,b):
 D=np.empty((len(a),len(oh)))
 for i in range(len(a)):
  _,_,D[i]=g.inv(np.full(len(oh),a[i]),np.full(len(oh),b[i]),hlon,hlat)
 ii=D.argmin(axis=1); return ii,D[np.arange(len(a)),ii],D
idx,d,dm=nearest(lon,lat); idxc,dc,dmc=nearest(clon,clat)
print('distance km percentiles',np.percentile(d/1000,[0,50,95,99,100]))
print('centroid changed',sum(idx!=idxc),'difference p50 95 99 max',np.percentile(np.abs(dc-d)/1000,[50,95,99,100]))
ha=hs[(hs.state.eq('AZ')) & hs.status.eq('OPEN')].reset_index(drop=True)
daz=np.empty((len(t),len(ha)))
for i in range(len(t)): _,_,daz[i]=g.inv(np.full(len(ha),lon[i]),np.full(len(ha),lat[i]),ha.longitude.values,ha.latitude.values)
ia=daz.argmin(1)
print('all vs AZ only changed',sum(oh.iloc[idx].hospital_id.values!=ha.iloc[ia].hospital_id.values),'max distance diff km',np.max(np.abs(daz.min(1)-d))/1000)
tr=Transformer.from_crs(4326,5070,always_xy=True);x,y=tr.transform(lon,lat);hx,hy=tr.transform(hlon,hlat);dp=cdist(np.c_[x,y],np.c_[hx,hy]);ip=dp.argmin(1)
print('planar assignment changed',sum(ip!=idx),'abs dist discrepancy km',np.percentile(np.abs(dp[np.arange(len(t)),ip]-d)/1000,[50,95,99,100]))
changed=np.where(ip!=idx)[0]
print('changed sample',[(t.iloc[i].GEOID,oh.iloc[idx[i]].hospital_id,oh.iloc[ip[i]].hospital_id,round(d[i]/1000,3),round(dp[i,ip[i]]/1000,3)) for i in changed[:10]])
