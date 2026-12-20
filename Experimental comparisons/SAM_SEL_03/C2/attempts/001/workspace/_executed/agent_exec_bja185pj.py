import os, pandas as pd, geopandas as gpd, numpy as np
from pathlib import Path
from pyproj import Geod
base=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
r=pd.read_csv(ws/'results.csv',dtype={'GEOID':str})
g=gpd.read_file(base/'tracts_az.gpkg'); p=g[(g.STATEFP=='04')&(g.COUNTYFP=='021')].copy().set_index('GEOID')
h=pd.read_csv(base/'hospitals.csv'); h=h[(h.state=='AZ')&(h.status=='OPEN')].copy()
# Independent validation of every result's distance/hospital ID using direct scalar geodesic evaluation.
geod=Geod(ellps='WGS84'); bad=[]; direct=[]
for _,row in r.iterrows():
 t=p.loc[row.GEOID]
 vals=[]
 for _,f in h.iterrows():
  _,_,m=geod.inv(float(t.INTPTLON),float(t.INTPTLAT),float(f.longitude),float(f.latitude))
  vals.append((m,int(f.hospital_id)))
 dm,dh=min(vals)
 direct.append(dm/1000)
 if dh!=row.nearest_open_hospital_id or abs(dm/1000-row.nearest_distance_km)>.00051: bad.append((row.GEOID,dh,row.nearest_open_hospital_id,dm/1000,row.nearest_distance_km))
print('direct nearest comparisons',len(r),'mismatches',len(bad),bad[:3])
print('GEOID source/output',len(p),len(r),p.index.is_unique,r.GEOID.is_unique, set(r.GEOID)==set(p.index))
# check metadata, geometry points representative coords and counts output consistency in different implementation
print('CRS',g.crs,'pinal valid',p.geometry.is_valid.all(),'AZ open IDs unique',h.hospital_id.is_unique,'coord nulls',h[['latitude','longitude']].isna().sum().to_dict())
print('AZ open bbox',h.longitude.min(),h.longitude.max(),h.latitude.min(),h.latitude.max())
print('vintage attributes available',g.columns.tolist(),'hospital fields',h.columns.tolist())
