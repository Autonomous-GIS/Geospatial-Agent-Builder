import os,pandas as pd
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(r/'hospitals.csv',dtype={'hospital_id':'string'})
d=pd.read_csv(Path(os.environ['AGENT_WORKSPACE'])/'threshold_check.csv')
ids=d.nearest_open_pa_hospital_id.unique()
print(h[h.hospital_id.isin(ids)][['hospital_id','name','state','county','type','status','latitude','longitude']].to_string(index=False))