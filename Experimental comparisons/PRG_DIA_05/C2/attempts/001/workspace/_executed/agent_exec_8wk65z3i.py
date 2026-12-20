# identify sphere disagreement and near-tie diagnostic
import geopandas as gpd,pandas as pd,numpy as np,os
from pathlib import Path
from pyproj import Geod
r=Path(os.environ['AGENT_DATA_DIR']);t=gpd.read_file(r/'tracts_az.gpkg');h=pd.read_csv(r/'hospitals.csv');h=h[h.status.str.upper().eq('OPEN')].reset_index(drop=True);g=Geod(ellps='WGS84')
ge=np.empty((len(t),len(h)))
for i in range(len(t)): _,_,ge[i]=g.inv(np.full(len(h),float(t.INTPTLON.iloc[i])),np.full(len(h),float(t.INTPTLAT.iloc[i])),h.longitude.values,h.latitude.values)
lat=np.deg2rad(t.INTPTLAT.astype(float).values[:,None]);lon=np.deg2rad(t.INTPTLON.astype(float).values[:,None]);hl=np.deg2rad(h.latitude.values[None,:]);ho=np.deg2rad(h.longitude.values[None,:]);a=np.sin((hl-lat)/2)**2+np.cos(lat)*np.cos(hl)*np.sin((ho-lon)/2)**2;hv=2*6371008.8*np.arcsin(np.sqrt(a))
i1=ge.argmin(1);i2=hv.argmin(1)
for i in np.where(i1!=i2)[0]:
 print(t.GEOID.iloc[i], [(h.hospital_id.iloc[j],round(ge[i,j]/1000,5),round(hv[i,j]/1000,5)) for j in np.argsort(ge[i])[:4]])
print('ties tolerance 1e-6m',sum(np.sum(np.abs(row-row.min())<1e-6)>1 for row in ge))
