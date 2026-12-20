import geopandas as gpd,pandas as pd,numpy as np,os
from pathlib import Path
from pyproj import Geod,Transformer
from scipy.spatial.distance import cdist
r=Path(os.environ['AGENT_DATA_DIR']);t=gpd.read_file(r/'tracts_az.gpkg');h=pd.read_csv(r/'hospitals.csv');h=h[h.status.str.strip().str.upper().eq('OPEN')].reset_index(drop=True)
lat=t.INTPTLAT.astype(float).to_numpy();lon=t.INTPTLON.astype(float).to_numpy(); fl=h.latitude.to_numpy();fo=h.longitude.to_numpy();G=Geod(ellps='WGS84'); D=np.empty((len(t),len(h)))
for i in range(len(t)): _,_,D[i]=G.inv(np.full(len(h),lon[i]),np.full(len(h),lat[i]),fo,fl)
j=D.argmin(1); nearest=D[np.arange(len(t)),j]
tr=Transformer.from_crs(4326,5070,always_xy=True);x,y=tr.transform(lon,lat);fx,fy=tr.transform(fo,fl);P=cdist(np.c_[x,y],np.c_[fx,fy]);
# haversine same selected nearest pair
radian=np.pi/180;a=lat*radian;b=lon*radian;c=fl[j]*radian;e=fo[j]*radian; hav=2*6371008.8*np.arcsin(np.sqrt(np.sin((c-a)/2)**2+np.cos(a)*np.cos(c)*np.sin((e-b)/2)**2))
print('same geodesic-selected candidate planar residual km p50 95 99 max',np.percentile(np.abs(P[np.arange(len(t)),j]-nearest)/1000,[50,95,99,100]))
print('haversine residual km p50 95 99 max',np.percentile(np.abs(hav-nearest)/1000,[50,95,99,100]))
