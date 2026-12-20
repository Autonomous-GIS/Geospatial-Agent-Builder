import os, pandas as pd, geopandas as gpd, numpy as np
from pathlib import Path
from pyproj import Geod
b=Path(os.environ['AGENT_DATA_DIR']); w=Path(os.environ['AGENT_WORKSPACE'])
r=pd.read_csv(w/'results.csv',dtype={'GEOID':str,'nearest_hospital_id':str})
h=pd.read_csv(b/'hospitals.csv',dtype={'hospital_id':str}); h=h[h.status.astype('string').str.strip().str.upper().eq('OPEN')].copy(); h.latitude=pd.to_numeric(h.latitude,errors='coerce');h.longitude=pd.to_numeric(h.longitude,errors='coerce');h=h[h.latitude.between(-90,90)&h.longitude.between(-180,180)]
t=gpd.read_file(b/'tracts_tx.gpkg'); t=t[t.GEOID.astype(str).str.startswith('48453')].copy(); ids=t.GEOID.astype(str).to_numpy()
points=t.to_crs(26914).geometry.representative_point().to_crs(4326)
coords=pd.DataFrame({'GEOID':ids,'lon':points.x.to_numpy(),'lat':points.y.to_numpy()}).set_index('GEOID').loc[r.GEOID]
g=Geod(ellps='WGS84'); lo=coords.lon.to_numpy();la=coords.lat.to_numpy(); hlon=h.longitude.to_numpy();hlat=h.latitude.to_numpy()
_,_,d=g.inv(np.broadcast_to(lo[:,None],(len(lo),len(h))),np.broadcast_to(la[:,None],(len(la),len(h))),np.broadcast_to(hlon[None,:],(len(lo),len(h))),np.broadcast_to(hlat[None,:],(len(lo),len(h))))
ix=d.argmin(1); true_ids=h.iloc[ix].hospital_id.astype(str).to_numpy(); true_km=d[np.arange(len(ix)),ix]/1000
print('eligible hospitals',len(h),'states',sorted(h.state.dropna().unique()))
print('independent nearest ID exact matches',int((true_ids==r.nearest_hospital_id).sum()),'of',len(r),'distance max abs km',float(np.max(np.abs(true_km-r.nearest_hospital_distance_km))))
a=pd.read_csv(b/'acs_tx.csv',dtype={'GEOID':str}); at=a[a.GEOID.str.startswith('48453')]
print('geographic count/id match',len(t),len(at),set(t.GEOID)==set(at.GEOID),'ACS sums',at.total_population_est.sum(),at.below_poverty_est.sum(),at.poverty_universe_est.sum())
raw=pd.read_csv(b/'hospitals.csv'); raw.loc[raw.status.eq('OPEN'),'latitude']=pd.to_numeric(raw.loc[raw.status.eq('OPEN'),'latitude'],errors='coerce')
print('open count',sum(raw.status.eq('OPEN')),'eligible count',len(h),'outside-nearest',int((r.nearest_hospital_county_fips!='48453').sum()))
