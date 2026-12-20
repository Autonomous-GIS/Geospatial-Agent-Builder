import pandas as pd, pathlib, os, numpy as np
from pyproj import Geod
r=pathlib.Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(r/'hospitals.csv'); t=d[(d.state=='FL')&(d.county=='Broward')&(d.county_fips==12011)].copy(); print('open bed sum',t[t.status=='OPEN'].beds.sum(),'min',t[t.status=='OPEN'].beds.min(),'median',t[t.status=='OPEN'].beds.median(),'max',t[t.status=='OPEN'].beds.max()); print('type beds',t[t.status=='OPEN'].groupby('type').beds.agg(['count','sum','min','max']).to_dict('index'))
g=Geod(ellps='WGS84'); pairs=[]
a=t.reset_index(drop=True)
for i in range(len(a)):
 for j in range(i+1,len(a)):
  _,_,m=g.inv(a.longitude.iloc[i],a.latitude.iloc[i],a.longitude.iloc[j],a.latitude.iloc[j])
  if m<250:pairs.append((int(a.hospital_id.iloc[i]),int(a.hospital_id.iloc[j]),round(m,1)))
print('pairs <250m',pairs)
print('ID dup all',d.hospital_id.duplicated().sum(),'name unique target',t.name.nunique(),'all name vals target',t.name.value_counts().to_dict())
print('bed null target',t.beds.isna().sum(),'negative',int((t.beds<=0).sum()))