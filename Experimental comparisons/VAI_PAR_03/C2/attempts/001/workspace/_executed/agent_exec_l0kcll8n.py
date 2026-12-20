import os,pandas as pd
from pathlib import Path
h=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'hospitals.csv',dtype={'hospital_id':'string'})
d=pd.read_csv(Path(os.environ['AGENT_WORKSPACE'])/'threshold_check.csv',dtype={'nearest_open_pa_hospital_id':'string'})
print('result id',repr(d.nearest_open_pa_hospital_id.iloc[0]))
print('all contains',h.hospital_id.eq(d.nearest_open_pa_hospital_id.iloc[0]).sum())
print(h[h.hospital_id.str.contains('8917745',regex=False)][['hospital_id','name','state','county','latitude','longitude']].to_string(index=False))
print(h.hospital_id.dtype,d.nearest_open_pa_hospital_id.dtype)
