import geopandas as gpd,pandas as pd,numpy as np,os
from pyproj import Geod
from scipy.spatial import cKDTree
D=os.environ['AGENT_DATA_DIR']; t=gpd.read_file(os.path.join(D,'tracts_az.gpkg'))
t=t[(t.STATEFP=='04')&(t.COUNTYFP=='019')].copy().reset_index(drop=True)
t['latitude']=t.INTPTLAT.astype(float); t['longitude']=t.INTPTLON.astype(float)
h=pd.read_csv(os.path.join(D,'hospitals.csv')); h=h[h.status.eq('OPEN')].dropna(subset=['latitude','longitude']).copy().reset_index(drop=True)
hg=gpd.GeoDataFrame(h,geometry=gpd.points_from_xy(h.longitude,h.latitude),crs='EPSG:4326')
tg=gpd.GeoDataFrame(t,geometry=gpd.points_from_xy(t.longitude,t.latitude),crs='EPSG:4326')
crs='EPSG:26912'; tp=tg.to_crs(crs); hp=hg.to_crs(crs)
xy_t=np.c_[tp.geometry.x,tp.geometry.y]; xy_h=np.c_[hp.geometry.x,hp.geometry.y]
pdist,pidx=cKDTree(xy_h).query(xy_t)
# all pair WGS84 geodesics; return via broadcasting
geod=Geod(ellps='WGS84')
lon1=t.longitude.to_numpy()[:,None]; lat1=t.latitude.to_numpy()[:,None]; lon2=h.longitude.to_numpy()[None,:]; lat2=h.latitude.to_numpy()[None,:]
_,_,dm=geod.inv(np.broadcast_to(lon1,(len(t),len(h))),np.broadcast_to(lat1,(len(t),len(h))),np.broadcast_to(lon2,(len(t),len(h))),np.broadcast_to(lat2,(len(t),len(h))))
gidx=np.argmin(dm,axis=1); gdist=dm[np.arange(len(t)),gidx]/1000
pd_km=pdist/1000
match=pidx==gidx
absdiff=np.abs(pd_km-gdist); signed=pd_km-gdist
print('tracts/hospitals',len(t),len(h),'AZ/Pima hospitals',sum((h.state=='AZ')&(h.county_fips==4019)))
print('same',match.sum(),len(match),match.mean())
print('diff km',np.quantile(absdiff,[0,.5,.9,.95,.99,1]),'signed',signed.min(),signed.max())
print('relative pct',np.quantile(absdiff/gdist*100,[0,.5,.9,.95,.99,1]),'max dist',gdist.max())
print('>10m',sum(absdiff>.01),'>50m',sum(absdiff>.05),'>100m',sum(absdiff>.1),'>1%',sum(absdiff/gdist>.01))
print('different tracts:')
for i in np.where(~match)[0][:15]: print(t.GEOID.iloc[i],h.hospital_id.iloc[pidx[i]],h.name.iloc[pidx[i]],round(pd_km[i],4),h.hospital_id.iloc[gidx[i]],h.name.iloc[gidx[i]],round(gdist[i],4),round(absdiff[i]*1000,2))