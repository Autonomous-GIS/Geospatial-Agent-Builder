import pandas as pd, os
h=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv')); h=h[(h.state=='TX')&(h.county=='Harris')&(h.status=='OPEN')].copy()
g=h.groupby(['latitude','longitude']).size(); print('open rows',len(h),'exact dup group counts',g[g>1].to_dict()); print('unique',g.size)
# Rounded to 4 decimals, closest neighbor distance in meters
from scipy.spatial.distance import pdist,squareform
import numpy as np
xy=h[['longitude','latitude']].values; # approximate local metric
x=xy[:,0]*111320*np.cos(np.deg2rad(29.8)); y=xy[:,1]*110540
D=squareform(pdist(np.c_[x,y])); np.fill_diagonal(D,np.inf)
print('minimum',D.min());
for threshold in [10,25,50,100,250,500]:
 print(threshold, int((D<threshold).sum()/2),len(set(np.where(D<threshold)[0])))
