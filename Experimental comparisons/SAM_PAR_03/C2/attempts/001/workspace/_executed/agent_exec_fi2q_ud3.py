# Geodesic cross-check for near pairs, both thresholds
import os,pandas as pd, geopandas as gpd,numpy as np
from pathlib import Path
from pyproj import Geod
b=Path(os.environ['AGENT_DATA_DIR']); tr=gpd.read_file(b/'tracts_az.gpkg',layer='tracts'); tr=tr[(tr.STATEFP=='04')&(tr.COUNTYFP=='021')]
h=pd.read_csv(b/'hospitals.csv'); h=h[h.status.eq('OPEN')]
lat=pd.to_numeric(tr.INTPTLAT).to_numpy(); lon=pd.to_numeric(tr.INTPTLON).to_numpy()
tm=gpd.GeoDataFrame(geometry=gpd.points_from_xy(lon,lat,crs='EPSG:4326')).to_crs(26912)
hm=gpd.GeoDataFrame(geometry=gpd.points_from_xy(h.longitude,h.latitude,crs='EPSG:4326')).to_crs(26912)
geod=Geod(ellps='WGS84'); crossed={5000:0,10000:0}; n=0; md=0
for i,pt in enumerate(tm.geometry):
 ds=np.array([pt.distance(q) for q in hm.geometry])
 for j in np.where(ds<10100)[0]:
  _,_,gd=geod.inv(lon[i],lat[i],float(h.longitude.iloc[j]),float(h.latitude.iloc[j])); n+=1; md=max(md,abs(ds[j]-gd))
  for threshold in crossed:
   crossed[threshold] += int((ds[j]<=threshold)!=(gd<=threshold))
print(n,md,crossed)
