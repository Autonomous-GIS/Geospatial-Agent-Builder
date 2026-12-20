import geopandas as gpd,pandas as pd,numpy as np,os
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']);t=gpd.read_file(r/'tracts_az.gpkg');h=pd.read_csv(r/'hospitals.csv');h=h[h.status.str.upper().eq('OPEN')]
lat=np.deg2rad(t.INTPTLAT.astype(float).values[:,None]); lon=np.deg2rad(t.INTPTLON.astype(float).values[:,None]); hl=np.deg2rad(h.latitude.values[None,:]); ho=np.deg2rad(h.longitude.values[None,:]);
dlat=hl-lat;dlon=ho-lon;a=np.sin(dlat/2)**2+np.cos(lat)*np.cos(hl)*np.sin(dlon/2)**2;hav=2*6371008.8*np.arcsin(np.sqrt(np.clip(a,0,1)))
from pyproj import Geod
g=Geod(ellps='WGS84'); ge=np.empty_like(hav)
for i in range(len(t)): _,_,ge[i]=g.inv(np.full(len(h),float(t.INTPTLON.iloc[i])),np.full(len(h),float(t.INTPTLAT.iloc[i])),h.longitude.values,h.latitude.values)
ig=ge.argmin(1); ih=hav.argmin(1)
print('haversine changed',sum(ig!=ih),'distance residual absolute km p50,p95,max',np.percentile(np.abs(ge-hav)/1000,[50,95,99,100]))
print('nearest geod-vs-hav distance residual km',np.percentile(np.abs(ge[np.arange(len(t)),ig]-hav[np.arange(len(t)),ig])/1000,[50,95,99,100]))
print('min nearest gap m',np.percentile(np.partition(ge,1,axis=1)[:,1]-np.min(ge,axis=1),[0,1,5,50]))
