import os,pandas as pd,numpy as np
from pyproj import Transformer
from scipy.spatial import cKDTree
D=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv')); x=D[(D.state=='TX')&(D.county_fips==48201)&(D.status=='OPEN')].copy().reset_index(drop=True); tr=Transformer.from_crs(4326,26915,always_xy=True); pts=np.array(tr.transform(x.longitude.values,x.latitude.values)).T; tree=cKDTree(pts)
for r in (250,):
 for a,b in sorted(tree.query_pairs(r)):
  print(round(np.linalg.norm(pts[a]-pts[b]),1), x.iloc[a][['hospital_id','name','latitude','longitude','type','beds']].to_dict(),x.iloc[b][['hospital_id','name','latitude','longitude','type','beds']].to_dict())