import os,pathlib,pandas as pd,numpy as np
p=pathlib.Path(os.environ['AGENT_DATA_DIR']); w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
# recompute exact IDs both nearest arrays using same geodesic approach
from pyproj import Geod
tr=pd.read_file if False else None
import geopandas as gpd
tract=gpd.read_file(p/'tracts_tx.gpkg',where="STATEFP = '48' AND COUNTYFP = '453'")
h=pd.read_csv(p/'hospitals.csv',dtype={'hospital_id':str})
h.latitude=pd.to_numeric(h.latitude,errors='coerce'); h.longitude=pd.to_numeric(h.longitude,errors='coerce')
acute=h[(h.state=='TX')&(h.status=='OPEN')&h.type.isin({'GENERAL ACUTE CARE','CRITICAL ACCESS'})].copy()
allop=h[(h.state=='TX')&(h.status=='OPEN')&h.latitude.between(25,37)&h.longitude.between(-107,-93)].copy()
lat=tract.INTPTLAT.astype(float).to_numpy(); lon=tract.INTPTLON.astype(float).to_numpy(); geod=Geod(ellps='WGS84')
def nearest_id(df):
 _,_,d=geod.inv(np.broadcast_to(lon[:,None],(len(lon),len(df))),np.broadcast_to(lat[:,None],(len(lat),len(df))),np.broadcast_to(df.longitude.to_numpy()[None,:],(len(lat),len(df))),np.broadcast_to(df.latitude.to_numpy()[None,:],(len(lat),len(df))))
 ix=np.argmin(d,axis=1); return df.iloc[ix].hospital_id.astype(str).to_numpy(),d.min(axis=1)/1609.344
id1,dist1=nearest_id(acute); id2,dist2=nearest_id(allop)
print('IDs changed',int((id1!=id2).sum()), 'closer than acute',int((dist2<dist1-1e-6).sum()), 'mean any',np.average(dist2,weights=pd.read_csv(w/'travis_health_geography.csv').population_est))
