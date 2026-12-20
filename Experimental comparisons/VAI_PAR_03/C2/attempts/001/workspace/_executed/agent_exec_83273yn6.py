import os,pandas as pd,numpy as np
from pathlib import Path
from pyproj import Geod
r=Path(os.environ['AGENT_DATA_DIR']); gpd=__import__('geopandas').read_file(r/'tracts_pa.gpkg'); acs=pd.read_csv(r/'acs_pa.csv',dtype={'GEOID':'string'}); h=pd.read_csv(r/'hospitals.csv',dtype={'hospital_id':'string'})
c=gpd[(gpd.STATEFP=='42')&(gpd.COUNTYFP=='027')].copy(); hp=h[(h.state=='PA')&(h.status=='OPEN')]
G=Geod(ellps='WGS84')
allmins=[]
for _,t in c.iterrows():
 lat=float(t.INTPTLAT); lon=float(t.INTPTLON)
 _,_,ds=G.inv(np.full(len(hp),lon),np.full(len(hp),lat),hp.longitude.to_numpy(),hp.latitude.to_numpy()); ds=np.asarray(ds)
 ix=np.argsort(ds)
 allmins.append((t.GEOID,ds[ix[0]]/1000, ds[ix[1]]/1000,(ds[ix[1]]-ds[ix[0]]),hp.iloc[ix[0]].hospital_id))
print('near-tie minimum margin m',min(x[3] for x in allmins),'number gaps<1m',sum(x[3]<1 for x in allmins),'exact ties',sum(abs(x[3])<1e-6 for x in allmins))
print('selected checks',allmins[0],allmins[12],allmins[-1])