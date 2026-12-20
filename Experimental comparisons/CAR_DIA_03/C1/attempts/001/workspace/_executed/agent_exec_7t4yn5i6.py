import pandas as pd, os,numpy as np
from scipy.spatial.distance import pdist,squareform
h=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv')); h=h[(h.state=='TX')&(h.county=='Harris')&(h.status=='OPEN')].copy().reset_index(drop=True)
x=h.longitude*111320*np.cos(np.deg2rad(29.8)); y=h.latitude*110540; D=squareform(pdist(np.c_[x,y])); np.fill_diagonal(D,999999)
for i,j in zip(*np.where(np.triu(D<100,1))): print(round(D[i,j],1),h.loc[i,['hospital_id','name','type']].tolist(), h.loc[j,['hospital_id','name','type']].tolist())
