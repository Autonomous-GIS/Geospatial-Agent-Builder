import os,pandas as pd,numpy as np
from pyproj import Transformer
from scipy.spatial import cKDTree
D=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv')); x=D[(D.state=='TX')&(D.county_fips==48201)&(D.status=='OPEN')].copy()
t=Transformer.from_crs('EPSG:4326','EPSG:26915',always_xy=True); xx,yy=t.transform(x.longitude.values,x.latitude.values); pts=np.c_[xx,yy]; tree=cKDTree(pts)
d,idx=tree.query(pts,k=2)
print('nearest distances quantile',np.quantile(d[:,1],[0,.05,.1,.25,.5,.75,.9,.95,1]))
for r in [10,25,50,100,250]:
 pairs=tree.query_pairs(r)
 print('within',r,'pairs',len(pairs))
 if r==100:
  for a,b in sorted(pairs): print(round(np.linalg.norm(pts[a]-pts[b]),1),x.iloc[a]['name'],x.iloc[b]['name'])
