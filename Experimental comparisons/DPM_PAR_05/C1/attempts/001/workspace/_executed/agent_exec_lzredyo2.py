import pandas as pd, numpy as np
from scipy.spatial.distance import cdist
from pyproj import Transformer
p='/tmp/gis_run_vg21aj75/input/hospitals.csv'; df=pd.read_csv(p)
s=df[(df.state=='WA')&(df.county=='King')&(df.status=='OPEN')].copy().reset_index(drop=True)
tr=Transformer.from_crs('EPSG:4326','EPSG:32610',always_xy=True)
x,y=tr.transform(s.longitude.to_numpy(),s.latitude.to_numpy()); D=cdist(np.c_[x,y],np.c_[x,y]);
for threshold in [0.1,50,100,250,500,1000]:
 pairs=[(i,j,D[i,j]) for i in range(len(s)) for j in range(i+1,len(s)) if D[i,j]<=threshold]
 print('\n',threshold,'pairs',len(pairs))
 for i,j,d in pairs: print(round(d,1),s.loc[i,'hospital_id'],s.loc[i,'beds'],s.loc[i,'type'],'|',s.loc[j,'hospital_id'],s.loc[j,'beds'],s.loc[j,'type'])
