import os,pathlib,geopandas as gpd,pandas as pd,numpy as np
from pyproj import Geod
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); t=gpd.read_file(root/'tracts_az.gpkg'); h=pd.read_csv(root/'hospitals.csv'); h=h[h.status.eq('OPEN')].copy()
lon=t.INTPTLON.astype(float).to_numpy(); lat=t.INTPTLAT.astype(float).to_numpy(); hlon=h.longitude.to_numpy(); hlat=h.latitude.to_numpy()
geod=Geod(ellps='WGS84')
D=np.empty((len(t),len(h)))
for i in range(len(t)):
    _,_,d=geod.inv(np.full(len(h),lon[i]),np.full(len(h),lat[i]),hlon,hlat)
    D[i]=d/1000
ix=D.argmin(1); order=np.partition(D,1,axis=1); d1=D[np.arange(len(t)),ix]; d2=order[:,1]
print('nearest state',h.iloc[ix].state.value_counts().to_dict(),'km range',d1.min(),d1.max(),'median',np.median(d1))
print('nearest non AZ',sum(h.iloc[ix].state.to_numpy()!='AZ'))
# Degree Euclidean and haversine
DG=np.hypot((lon[:,None]-hlon),lat[:,None]-hlat); ixdeg=DG.argmin(1)
print('degree assignment diffs',np.sum(ixdeg!=ix))
# compare sphere haversine (vectorized) result
rad=np.pi/180
p1=lat[:,None]*rad; p2=hlat[None,:]*rad; dl=(hlon[None,:]-lon[:,None])*rad; dp=p2-p1
x=np.sin(dp/2)**2+np.cos(p1)*np.cos(p2)*np.sin(dl/2)**2
hav=6371.0088*2*np.arcsin(np.sqrt(np.minimum(1,x)))
ixhav=hav.argmin(1)
print('haversine disagreements',np.sum(ixhav!=ix),'max distance diff',np.max(abs(hav[np.arange(len(t)),ix]-d1)))
# closest margin records, degree disagreements
bad=np.flatnonzero(ixdeg!=ix)
for i in bad[:15]: print(t.GEOID.iloc[i],h.hospital_id.iloc[ix[i]],h.hospital_id.iloc[ixdeg[i]],round(d1[i],3),round(d2[i],3),t.INTPTLAT.iloc[i],t.INTPTLON.iloc[i])
print('smallest margin', sorted(zip(d2-d1,t.GEOID))[:10])