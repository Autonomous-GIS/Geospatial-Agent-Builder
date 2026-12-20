import os,pandas as pd,json
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR'])
h=pd.read_csv(r/'hospitals.csv'); p=pd.read_csv(r/'county_population.csv',dtype={'GEOID':str,'county_fips':str});
print('Hosp state counts',h.state.value_counts().to_dict())
print('hospital Texas rows',len(h[h.state=='TX'])); print(h[h.state=='TX'].head(12).to_string(index=False));
print('pop state counts',p.state_name.value_counts().to_dict()); tx=p[p.state_name.str.lower()=='texas']; print('tx pop rows',len(tx)); print(tx.to_string(index=False))
print('tx hospital types/status',h[h.state=='TX'].type.value_counts().to_dict(),h[h.state=='TX'].status.value_counts().to_dict())
