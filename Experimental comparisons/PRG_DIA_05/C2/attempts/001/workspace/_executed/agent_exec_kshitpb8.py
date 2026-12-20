import geopandas as gpd,pandas as pd,numpy as np,os
from pathlib import Path
from pyproj import Geod,Transformer
from scipy.spatial.distance import cdist
r=Path(os.environ['AGENT_DATA_DIR']);t=gpd.read_file(r/'tracts_az.gpkg'); h=pd.read_csv(r/'hospitals.csv'); oh=h[h.status.str.strip().str.upper().eq('OPEN')].copy().reset_index(drop=True)
g=Geod(ellps='WGS84'); lo=t.INTPTLON.astype(float).values;la=t.INTPTLAT.astype(float).values; hl=oh.longitude.values;ha=oh.latitude.values
D=np.empty((len(t),len(oh)))
for i in range(len(t)): _,_,D[i]=g.inv(np.full(len(oh),lo[i]),np.full(len(oh),la[i]),hl,ha)
idx=D.argmin(1); d=D[np.arange(len(t)),idx]
cent=t.to_crs(5070).geometry.centroid.to_crs(4326);cl=np.array([p.x for p in cent]);ca=np.array([p.y for p in cent]); Dc=np.empty_like(D)
for i in range(len(t)): _,_,Dc[i]=g.inv(np.full(len(oh),cl[i]),np.full(len(oh),ca[i]),hl,ha)
ic=Dc.argmin(1)
print('point outside polygon',sum(not geom.covers(__import__('shapely').geometry.Point(x,y)) for geom,x,y in zip(t.geometry,lo,la)))
print('internal point vs centroid changed examples')
for i in np.where(idx!=ic)[0][:30]:
 a=oh.iloc[idx[i]]; b=oh.iloc[ic[i]]
 print(t.iloc[i].GEOID, 'area km2',round(t.iloc[i].geometry.area*111**2,1),'pointoffset km',round(g.inv(lo[i],la[i],cl[i],ca[i])[2]/1000,2), 'int',a.hospital_id,round(d[i]/1000,3),'cent',b.hospital_id,round(Dc[i,ic[i]]/1000,3))
# projected changed distances/geod alternative
tr=Transformer.from_crs(4326,5070,always_xy=True);x,y=tr.transform(lo,la);hx,hy=tr.transform(hl,ha); P=cdist(np.c_[x,y],np.c_[hx,hy]);ip=P.argmin(1)
print('planar differs details')
for i in np.where(idx!=ip)[0]:
 order=np.argsort(D[i])[:3]; po=np.argsort(P[i])[:3]
 print(t.iloc[i].GEOID,'geod',[(int(oh.iloc[j].hospital_id),round(D[i,j]/1000,5)) for j in order], 'planar',[(int(oh.iloc[j].hospital_id),round(P[i,j]/1000,5)) for j in po])
