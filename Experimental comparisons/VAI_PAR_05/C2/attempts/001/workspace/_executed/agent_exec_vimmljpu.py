import pandas as pd,os
from pathlib import Path
h=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'hospitals.csv')
print(h[h.hospital_id.isin([81532026,33932958])][['hospital_id','county','county_fips','beds','status','type','latitude','longitude']].to_string(index=False))