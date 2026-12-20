import os,pandas as pd,numpy as np,fiona
from pyproj import Geod
p=os.environ['AGENT_DATA_DIR'];h=pd.read_csv(p+'/hospitals.csv');o=h[(h.state=='AZ')&(h.status=='OPEN')].reset_index(drop=True)
with fiona.open(p+'/tracts_az.gpkg') as s:t=pd.DataFrame([dict(x['properties']) for x in s])
la=t.INTPTLAT.astype(float).values;lo=t.INTPTLON.astype(float).values;hl=o.latitude.values;ho=o.longitude.values
r=6371.0088;a=np.sin(np.radians(hl[None,:]-la[:,None])/2)**2+np.cos(np.radians(la[:,None]))*np.cos(np.radians(hl[None,:]))*np.sin(np.radians(ho[None,:]-lo[:,None])/2)**2; H=2*r*np.arcsin(np.sqrt(a));
g=Geod(ellps='WGS84');G=[]
for i in range(len(t)):
 _,_,d=g.inv(np.full(len(o),lo[i]),np.full(len(o),la[i]),ho,hl);G.append(d/1000)
G=np.array(G); diff=np.where(H.argmin(1)!=G.argmin(1))[0]
for i in diff:
 print(t.GEOID[i], 'geo',o.iloc[G[i].argmin()].hospital_id,G[i].min(),'hav',o.iloc[H[i].argmin()].hospital_id,H[i].min())
 js=np.argsort(G[i])[:3]
 for j in js: print(' ',o.iloc[j].hospital_id, G[i,j],H[i,j])