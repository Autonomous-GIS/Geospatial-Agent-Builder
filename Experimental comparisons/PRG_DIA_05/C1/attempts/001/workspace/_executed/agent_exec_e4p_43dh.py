import os,pathlib,geopandas as gpd,pandas as pd,numpy as np
from pyproj import Geod,Transformer
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); t=gpd.read_file(root/'tracts_az.gpkg'); h=pd.read_csv(root/'hospitals.csv'); h=h[h.status.eq('OPEN')].reset_index(drop=True)
lon=t.INTPTLON.astype(float).to_numpy(); lat=t.INTPTLAT.astype(float).to_numpy(); hlon=h.longitude.to_numpy(); hlat=h.latitude.to_numpy()
g=Geod(ellps='WGS84'); D=[]
for x,y in zip(lon,lat): D.append(g.inv(np.full(len(h),x),np.full(len(h),y),hlon,hlat)[2]/1000)
D=np.array(D); ix=D.argmin(1); so=np.sort(D,axis=1); d1=so[:,0]; d2=so[:,1]
rad=np.pi/180;p1=lat[:,None]*rad;p2=hlat[None,:]*rad;dl=(hlon[None,:]-lon[:,None])*rad;dp=p2-p1
z=np.sin(dp/2)**2+np.cos(p1)*np.cos(p2)*np.sin(dl/2)**2
hav=6371.0088*2*np.arcsin(np.sqrt(np.minimum(1,z))); ih=hav.argmin(1)
q=np.flatnonzero(ix!=ih)
for i in q:
 print('mismatch',i,t.GEOID.iloc[i], 'point',lat[i],lon[i])
 for j in np.argsort(D[i])[:4]: print(h.hospital_id.iloc[j],h['name'].iloc[j],h.state.iloc[j],h.latitude.iloc[j],h.longitude.iloc[j], 'geod',D[i,j], 'hav',hav[i,j])
 print('margin',d2[i]-d1[i])
# nearest distances boundary/sample and AZ hospitals counts
print('all az open',sum(h.state.eq('AZ')))
# differences centroid representative point assignments
cent=t.geometry.centroid.to_crs(5070).to_crs(4326)
clon=cent.x.to_numpy();clat=cent.y.to_numpy()
Dc=[]
for x,y in zip(clon,clat): Dc.append(g.inv(np.full(len(h),x),np.full(len(h),y),hlon,hlat)[2]/1000)
Dc=np.array(Dc); ic=Dc.argmin(1)
print('centroid differences',sum(ic!=ix),'dist range diff max',np.max(abs(Dc[np.arange(len(t)),ic]-d1)))
# local equal distance? count exact/within 1m
print('within 1m competing',np.sum(d2-d1<=.001),'within 10m',np.sum(d2-d1<=.01),'min margin',min(d2-d1))
