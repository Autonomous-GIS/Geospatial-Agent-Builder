import os,pandas as pd,numpy as np
from scipy.spatial import cKDTree
from pyproj import Transformer
D=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv')); x=D[(D.state=='TX')&(D.county_fips==48201)&(D.status=='OPEN')].reset_index(drop=True); tr=Transformer.from_crs(4326,26915,always_xy=True); pts=np.array(tr.transform(x.longitude.values,x.latitude.values)).T
for r in [100,250]:
 pairs=cKDTree(pts).query_pairs(r); adj={i:set() for i in range(len(x))}
 for a,b in pairs:adj[a].add(b);adj[b].add(a)
 comps=[]; seen=set()
 for i in range(len(x)):
  if i in seen:continue
  st=[i]; seen.add(i); c=[]
  while st:
   a=st.pop();c.append(a)
   for b in adj[a]:
    if b not in seen: seen.add(b);st.append(b)
  comps.append(c)
 print(r,[len(c) for c in comps if len(c)>1])
 for c in comps:
  if len(c)>1:print([(int(x.iloc[i].hospital_id),round(x.iloc[i].latitude,5),round(x.iloc[i].longitude,5)) for i in c])