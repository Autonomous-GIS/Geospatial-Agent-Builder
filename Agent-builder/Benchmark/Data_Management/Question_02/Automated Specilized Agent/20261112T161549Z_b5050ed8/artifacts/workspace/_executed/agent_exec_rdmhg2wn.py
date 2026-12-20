import os,json, pandas as pd, numpy as np, hashlib
base=os.environ['AGENT_DATA_DIR']; a=pd.read_csv(os.path.join(base,'facility_snapshot_a.csv'),dtype=str,keep_default_na=False); b=pd.read_csv(os.path.join(base,'facility_snapshot_b.csv'),dtype=str,keep_default_na=False)
print('A/B',a.shape,b.shape)
print('dup uid',a.uid.duplicated().sum(),b.uid.duplicated().sum(),'blank uid',(a.uid=='').sum(),(b.uid=='').sum())
print('column deltas',set(a.columns)-set(b.columns),set(b.columns)-set(a.columns))
sa,sb=set(a.uid),set(b.uid)
print('unique ids',len(sa),len(sb),'overlap',len(sa&sb),'onlyA',len(sa-sb),'onlyB',len(sb-sa),'B subset A',sb<=sa)
print('A only samples',a[a.uid.isin(list(sa-sb))][['uid','facname','facgroup','datasource']].head(10).to_dict('records'))
print('B only samples',b[b.uid.isin(list(sb-sa))][['uid','facility_name','facgroup','datasource']].head(10).to_dict('records'))
