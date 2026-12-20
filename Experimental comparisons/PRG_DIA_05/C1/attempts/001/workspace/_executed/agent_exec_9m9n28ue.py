import os,pathlib,geopandas as gpd,pandas as pd,numpy as np
from pyproj import Geod
r=pathlib.Path(os.environ['AGENT_DATA_DIR']);t=gpd.read_file(r/'tracts_az.gpkg');h=pd.read_csv(r/'hospitals.csv');h=h[h.status.eq('OPEN')].reset_index(drop=True)
lon=t.INTPTLON.astype(float).to_numpy();lat=t.INTPTLAT.astype(float).to_numpy();hlon=h.longitude.to_numpy();hlat=h.latitude.to_numpy();g=Geod(ellps='WGS84')
D=np.array([g.inv(np.full(len(h),x),np.full(len(h),y),hlon,hlat)[2]/1000 for x,y in zip(lon,lat)]);ix=D.argmin(1);d=D[np.arange(len(t)),ix]
# centroid via projected polygons
c=t.to_crs(5070).geometry.centroid.to_crs(4326);clon=c.x.to_numpy();clat=c.y.to_numpy()
Dc=np.array([g.inv(np.full(len(h),x),np.full(len(h),y),hlon,hlat)[2]/1000 for x,y in zip(clon,clat)]);ic=Dc.argmin(1);dc=Dc[np.arange(len(t)),ic]
print('centroid differ',sum(ix!=ic),'distance from internal point median,max',np.median(g.inv(lon,lat,clon,clat)[2]/1000),np.max(g.inv(lon,lat,clon,clat)[2]/1000))
print('changes examples')
for i in np.flatnonzero(ix!=ic)[:8]:print(t.GEOID.iloc[i],h.hospital_id.iloc[ix[i]],h.hospital_id.iloc[ic[i]],round(d[i],2),round(dc[i],2),round(g.inv(lon[i],lat[i],clon[i],clat[i])[2]/1000,2))
# projected EPSG 26912 distances
from pyproj import Transformer
tr=Transformer.from_crs(4326,26912,always_xy=True); x,y=tr.transform(lon,lat); hx,hy=tr.transform(hlon,hlat)
DP=np.hypot(x[:,None]-hx[None,:],y[:,None]-hy[None,:])/1000; ip=DP.argmin(1)
print('UTM12 assignment diffs',sum(ip!=ix),'distance diff percent abs max',np.max(abs(DP[np.arange(len(t)),ix]-d))/d)
