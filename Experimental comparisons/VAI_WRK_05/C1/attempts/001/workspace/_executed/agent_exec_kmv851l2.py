import pandas as pd,geopandas as gpd, pathlib, os, numpy as np
from pyproj import Geod
r=pathlib.Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(r/'hospitals.csv');h=h[h.status.str.upper()=='OPEN'].dropna(subset=['latitude','longitude']);
t=gpd.read_file(r/'tracts_wa.gpkg');t=t[t.GEOID.str[:5].isin(['53033','53053'])].copy();pt=t.geometry.representative_point(); geod=Geod(ellps='WGS84');hlon=h.longitude.to_numpy();hlat=h.latitude.to_numpy(); dd=[]
for p in pt:
 _,_,d=geod.inv(np.full(len(h),p.x),np.full(len(h),p.y),hlon,hlat); dd.append(d.min()/1000)
t['km']=dd
for geoid in ['53033032800','53033031502','53033032706','53053073200','53053070100','53053073006']:
 q=t[t.GEOID==geoid].iloc[0]; print(geoid,q.NAME,round(q.km,2))
for c in ['53033','53053']:
 q=t[t.GEOID.str[:5]==c];print(c,'minmax',q.km.min(),q.km.max(),'p90',q.km.quantile(.9),'share gt10',(q.km>10).mean()*100)
