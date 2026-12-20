from pyproj import Geod
import geopandas as gpd,pandas as pd,numpy as np, os
from pathlib import Path
b=Path(os.environ['AGENT_DATA_DIR']); t=gpd.read_file(b/'tracts_az.gpkg'); h=pd.read_csv(b/'hospitals.csv'); t=t[(t.STATEFP=='04')&(t.COUNTYFP=='021')]
tlat=pd.to_numeric(t.INTPTLAT); tlon=pd.to_numeric(t.INTPTLON)
h=h[h.status.eq('OPEN')]
geod=Geod(ellps='WGS84')
# Check projected vs geodesic for candidate pairs within projected 10km
trp=gpd.GeoDataFrame(geometry=gpd.points_from_xy(tlon,tlat,crs='EPSG:4326')).to_crs(26912)
hp=gpd.GeoDataFrame(h,geometry=gpd.points_from_xy(h.longitude,h.latitude,crs='EPSG:4326')).to_crs(26912)
maxdiff=0; n=0; threshold_cross=[]
for i,pt in enumerate(trp.geometry):
 d=np.array([pt.distance(q) for q in hp.geometry]); cand=np.where(d<10100)[0]
 for j in cand:
  _,_,gd=geod.inv(float(tlon.iloc[i]),float(tlat.iloc[i]),float(h.longitude.iloc[j]),float(h.latitude.iloc[j]))
  diff=abs(d[j]-gd); maxdiff=max(maxdiff,diff); n+=1
  if (d[j]<=10000)!=(gd<=10000): threshold_cross.append((i,j,d[j],gd))
print('near pairs tested',n,'max absolute projected-geodesic difference m',maxdiff,'threshold crossings 10km',threshold_cross[:4], 'count',len(threshold_cross))
print('counts distribution',pd.DataFrame({'c5':[(trp.geometry[i].distance(hp.geometry[j])<=5000) for i in range(len(t)) for j in range(len(h))]}).shape)
