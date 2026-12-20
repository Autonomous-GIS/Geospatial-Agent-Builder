import os,pandas as pd
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'hospitals.csv'; d=pd.read_csv(p)
t=d[(d.state.str.strip().str.upper()=='TX')&(d.county.str.strip().str.upper()=='TRAVIS')]
print('TX Travis rows',len(t),'status',t.status.value_counts(dropna=False).to_dict(),'open',sum(t.status.str.upper()=='OPEN'),'unique ids',t.hospital_id.nunique())
print('overall IDs unique',d.hospital_id.nunique(),len(d),'bad coord',d.latitude.isna().sum(),d.longitude.isna().sum())