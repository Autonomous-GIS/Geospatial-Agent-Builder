import pandas as pd,os
from pathlib import Path
h=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'hospitals.csv',low_memory=False)
w=h[(h.state=='WA')&(h.status=='OPEN')]
k=w[w.county_fips==53033]
print('King rows',len(k),'unique IDs',k.hospital_id.nunique(),'WA rows',len(w),'unique IDs',w.hospital_id.nunique())
print('King boundaries proximity nearest by assigned county summary later')