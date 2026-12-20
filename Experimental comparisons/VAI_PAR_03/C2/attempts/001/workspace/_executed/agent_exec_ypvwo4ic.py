import os,pandas as pd
from pathlib import Path
d=pd.read_csv(Path(os.environ['AGENT_WORKSPACE'])/'threshold_check.csv')
print(d[['nearest_open_pa_hospital_id','nearest_open_pa_hospital_name']].head().to_string(index=False))
r=Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(r/'hospitals.csv',dtype={'hospital_id':'string'})
print(h[h.state.eq('PA')][['hospital_id','name','county','type']].head(12).to_string(index=False))