import os,json,pandas as pd,numpy as np, geopandas as gpd
from pathlib import Path
from pyproj import Geod
w=Path(os.environ['AGENT_WORKSPACE']); base=Path(os.environ['AGENT_DATA_DIR'])
# Independent per-tract audit against published CSV
tr=gpd.read_file(base/'tracts_az.gpkg',layer='tracts'); tr=tr[(tr.STATEFP=='04')&(tr.COUNTYFP=='021')].copy().sort_values('GEOID')
h=pd.read_csv(base/'hospitals.csv'); h=h[h.status.eq('OPEN')].copy()
r=pd.read_csv(w/'results.csv',dtype={'GEOID':'string'}).sort_values('GEOID')
lat=pd.to_numeric(tr.INTPTLAT).to_numpy(); lon=pd.to_numeric(tr.INTPTLON).to_numpy()
shape=(len(tr),len(h)); geod=Geod(ellps='WGS84')
_,_,d=geod.inv(np.broadcast_to(lon[:,None],shape),np.broadcast_to(lat[:,None],shape),np.broadcast_to(h.longitude.to_numpy()[None,:],shape),np.broadcast_to(h.latitude.to_numpy()[None,:],shape))
assert np.array_equal((d<=5000).sum(1),r.open_hospitals_within_5km.to_numpy())
assert np.array_equal((d<=10000).sum(1),r.open_hospitals_within_10km.to_numpy())
assert list(tr.GEOID.astype(str))==list(r.GEOID)
nonaz=h[h.state.ne('AZ')]
_,_,nd=geod.inv(np.broadcast_to(lon[:,None],(len(tr),len(nonaz))),np.broadcast_to(lat[:,None],(len(tr),len(nonaz))),np.broadcast_to(nonaz.longitude.to_numpy()[None,:],(len(tr),len(nonaz))),np.broadcast_to(nonaz.latitude.to_numpy()[None,:],(len(tr),len(nonaz))))
print('per tract exact match; closest non-AZ m',nd.min(),'nonAZ within10km',int((nd<=10000).sum()),'counts',int(r.open_hospitals_within_5km.sum()),int(r.open_hospitals_within_10km.sum()),int(r.zero_to_positive_5km_to_10km.sum()))
