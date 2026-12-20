import os,numpy as np,pandas as pd,fiona
from pyproj import Geod,Transformer
from scipy.spatial.distance import cdist
p=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(p+'/hospitals.csv'); O=h[h.state.eq('AZ')&h.status.eq('OPEN')].reset_index(drop=True)
with fiona.open(p+'/tracts_az.gpkg') as s: tr=pd.DataFrame([dict(f['properties']) for f in s])
lat=tr.INTPTLAT.astype(float).values; lon=tr.INTPTLON.astype(float).values
geo=Geod(ellps='WGS84'); D=[]
for a,b in zip(lat,lon):
 _,_,d=geo.inv(np.full(len(O),b),np.full(len(O),a),O.longitude.values,O.latitude.values);D.append(d/1000)
D=np.array(D); ix=D.argmin(1); dist=D[np.arange(len(tr)),ix]
transform=Transformer.from_crs(4326,5070,always_xy=True); tx,ty=transform.transform(lon,lat);hx,hy=transform.transform(O.longitude.values,O.latitude.values); DP=cdist(np.c_[tx,ty],np.c_[hx,hy])/1000; ip=DP.argmin(1); dis=ip!=ix
print('open AZ',len(O),'distance quantiles',np.quantile(dist,[0,.5,.9,.95,.99,1]),'projection mismatches',dis.sum())
for i in np.where(dis)[0]:
 order=np.argsort(D[i])[:3]; print(tr.GEOID[i], 'tract county',tr.COUNTYFP[i], 'INT',lat[i],lon[i]);
 for j in set(order.tolist()+[ip[i]]): print(' ',O.iloc[j].hospital_id,O.iloc[j].county,round(D[i,j],5),round(DP[i,j],5))
