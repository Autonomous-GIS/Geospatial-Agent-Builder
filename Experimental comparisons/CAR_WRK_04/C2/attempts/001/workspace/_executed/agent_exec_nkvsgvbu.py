import os, geopandas as gpd,pandas as pd
from shapely.geometry import Point
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(r/'tracts_pa.gpkg'); county=g[g.COUNTYFP.astype(str).str.zfill(3)=='027'].to_crs(26918).geometry.union_all(); h=pd.read_csv(r/'hospitals.csv'); h=h[(h.status=='OPEN')&h.latitude.between(-90,90)&h.longitude.between(-180,180)]
p=gpd.GeoDataFrame(h,geometry=gpd.points_from_xy(h.longitude,h.latitude),crs=4326).to_crs(26918)
p['d']=p.geometry.distance(county)
q=p[p.d<=5000]
print('county bounds km',tuple(round(v/1000,1) for v in county.bounds),'relevant hospitals',len(q))
print(q[['hospital_id','name','state','county','d']].sort_values('d').to_string(index=False))