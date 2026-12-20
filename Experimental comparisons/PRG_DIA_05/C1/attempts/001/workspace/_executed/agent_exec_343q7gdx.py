import os,pathlib,pandas as pd,numpy as np
h=pd.read_csv(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'hospitals.csv')
print(h.status.value_counts(dropna=False).to_string())
print('states',h.state.value_counts(dropna=False).to_dict())
print('open',len(h[h.status.eq('OPEN')]))
o=h[h.status.eq('OPEN')]
print('coords ranges',o.latitude.min(),o.latitude.max(),o.longitude.min(),o.longitude.max())
print('null coords',o[['latitude','longitude']].isna().sum().to_dict(),'dup id',h.hospital_id.duplicated().sum())
print('id dup rows',h[h.hospital_id.duplicated(False)].sort_values('hospital_id')[['hospital_id','name','status','latitude','longitude']].head(20).to_string(index=False))
print('cross AZ open',o[~o.state.eq('AZ')][['hospital_id','name','state','latitude','longitude']].head(20).to_string(index=False))