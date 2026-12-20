import pandas as pd, os, numpy as np
from sklearn.neighbors import BallTree
D=os.environ['AGENT_DATA_DIR']; d=pd.read_csv(D+'/hospitals.csv'); o=d[(d.state=='TX')&(d.county_fips==48201)&d.status.eq('OPEN')].copy().reset_index(drop=True)
coords=np.radians(o[['latitude','longitude']].values); tree=BallTree(coords,metric='haversine'); dist, idx=tree.query(coords,k=2); km=dist[:,1]*6371
for threshold in [25,50,100,200,500,1000]:
 print(threshold,(km*1000<threshold).sum(), sorted(km[km*1000<threshold]*1000)[:20])
ix=np.argsort(km)[:20]
for i in ix:
 j=idx[i,1]; print(round(km[i]*1000),o.iloc[i].hospital_id,o.iloc[i]['name'],o.iloc[j].hospital_id,o.iloc[j]['name'])
