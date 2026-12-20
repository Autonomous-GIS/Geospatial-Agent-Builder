import pandas as pd,geopandas as gpd,os,pathlib,numpy as np
from pyproj import Geod
r=pathlib.Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(r/'hospitals.csv');h=h[h.status.astype(str).str.strip().str.upper()=='OPEN'].copy();h['latitude']=pd.to_numeric(h.latitude,errors='coerce');h['longitude']=pd.to_numeric(h.longitude,errors='coerce');h=h.dropna(subset=['latitude','longitude']);
t=gpd.read_file(r/'tracts_wa.gpkg');t=t[t.GEOID.str[:5].isin(['53033','53053'])];p=t.geometry.representative_point(); lon=p.x.to_numpy();lat=p.y.to_numpy(); geod=Geod(ellps='WGS84');
min_dist=[]; min_idx=[]
for lo,la in zip(lon,lat):
 az1,az2,d=geod.inv(np.full(len(h),lo),np.full(len(h),la),h.longitude.to_numpy(),h.latitude.to_numpy()); i=np.argmin(d);min_dist.append(d[i]/1000);min_idx.append(i)
near=h.iloc[min_idx]; print('records',len(h),'nearest non-WA',int((near.state!='WA').sum()),'states',near.state.value_counts().head().to_dict(),'distance max',max(min_dist));
# compare geodesic to projected current nearest WA values? 
print('Any non-WA nearest rows',t.iloc[np.where(near.state.to_numpy()!='WA')[0]][['GEOID','NAME']].head().to_string(index=False))
