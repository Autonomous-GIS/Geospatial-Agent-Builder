import pandas as pd, numpy as np, fiona, os
from pyproj import Geod
from scipy.spatial.distance import cdist
p=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(p+'/hospitals.csv')
with fiona.open(p+'/tracts_az.gpkg') as src: tr=pd.DataFrame([dict(f['properties']) for f in src])
print('statuses',h.status.value_counts(dropna=False).to_dict(),'open',len(h[h.status.eq('OPEN')]),'types',h.type.value_counts().head(15).to_dict())
print('coords h bounds',h.latitude.min(),h.latitude.max(),h.longitude.min(),h.longitude.max(),'null',h[['latitude','longitude']].isna().sum().to_dict())
print('tract bounds INT',tr.INTPTLAT.astype(float).min(),tr.INTPTLAT.astype(float).max(),tr.INTPTLON.astype(float).min(),tr.INTPTLON.astype(float).max())
print('unique ids',h.hospital_id.nunique(), 'duplicates coords',h.duplicated(['latitude','longitude']).sum())
print('status weird',h.status.unique())
# geod pair arrays
O=h[h.status.eq('OPEN')].copy().reset_index(drop=True)
lonT=tr.INTPTLON.astype(float).values; latT=tr.INTPTLAT.astype(float).values
lonH=O.longitude.values; latH=O.latitude.values
geod=Geod(ellps='WGS84')
D=np.empty((len(tr),len(O)))
for i in range(len(tr)):
 _,_,d=geod.inv(np.full(len(O),lonT[i]),np.full(len(O),latT[i]),lonH,latH); D[i]=d/1000
idx=D.argmin(axis=1); mins=D[np.arange(len(tr)),idx]
print('nearest km quantiles',np.quantile(mins,[0,.1,.5,.9,.95,.99,1]))
print('nearest hosp count top',O.iloc[idx].hospital_id.value_counts().head(10).to_dict())
# distance compare haversine sphere radius mean and projected albers
from pyproj import Transformer
trans=Transformer.from_crs(4326,5070,always_xy=True)
tx,ty=trans.transform(lonT,latT); hx,hy=trans.transform(lonH,latH)
Dp=cdist(np.c_[tx,ty],np.c_[hx,hy])/1000
idxp=Dp.argmin(axis=1); dif=idxp!=idx
print('nearest disagreements geod/albers',dif.sum())
if dif.sum():
 for i in np.where(dif)[0][:25]: print(tr.iloc[i].GEOID, mins[i],O.iloc[idx[i]][['hospital_id','name','county']].to_dict(),Dp[i,idxp[i]],O.iloc[idxp[i]][['hospital_id','name','county']].to_dict())
