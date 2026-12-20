import os,pandas as pd,collections,hashlib,json
base=os.environ['AGENT_DATA_DIR']
for f in ['facility_snapshot_a.csv','facility_snapshot_b.csv']:
 d=pd.read_csv(os.path.join(base,f),dtype=str,keep_default_na=False)
 print(f,'boro',d['boro'].value_counts().head(10).to_dict(),'borocode',d['borocode'].value_counts().to_dict(),'city',d['city'].value_counts().head(5).to_dict())
 if f.endswith('_a.csv'): a=d
 else:b=d
uA=set(a.uid);uB=set(b.uid)
Aonly=a[a.uid.isin(uA-uB)]
print('Aonly top facgroup',Aonly.facgroup.value_counts().head(12).to_dict())
print('B facgroup',b.facgroup.value_counts().head(8).to_dict())
print('Unique value counts geography columns')
for c in ['facgroup','datasource','boro','borocode']:
 print(c,'A',a[c].nunique(),'B',b[c].nunique(),'shared',len(set(a[c])&set(b[c])))