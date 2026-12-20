import os,pathlib, pandas as pd,numpy as np, geopandas as gpd
from geographiclib.geodesic import Geodesic
r=pathlib.Path(os.environ['AGENT_DATA_DIR']);w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
t=gpd.read_file(r/'tracts_az.gpkg');h=pd.read_csv(r/'hospitals.csv');h=h[h.status.str.strip().str.upper().eq('OPEN')].reset_index(drop=True);out=pd.read_csv(w/'results.csv')
byid={int(v):i for i,v in enumerate(h.hospital_id)}
# deterministic sample spread, independent GeographicLib inverse and exhaustive destinations
inds=np.linspace(0,len(t)-1,40,dtype=int); issues=[]; max_delta=0
for i in inds:
 lat=float(t.INTPTLAT.iloc[i]);lon=float(t.INTPTLON.iloc[i])
 d=np.array([Geodesic.WGS84.Inverse(lat,lon,float(row.latitude),float(row.longitude))['s12']/1000 for row in h.itertuples()])
 j=int(d.argmin()); picked=byid[int(out.nearest_hospital_id.iloc[i])]
 max_delta=max(max_delta,abs(float(d[picked])-float(out.nearest_distance_km.iloc[i])))
 if j!=picked:issues.append((i,j,picked,d[j],d[picked]))
print('independent exhaustive check sample n=40; disagreements',len(issues),'selected-distance max abs diff km',max_delta,'issues',issues[:3])