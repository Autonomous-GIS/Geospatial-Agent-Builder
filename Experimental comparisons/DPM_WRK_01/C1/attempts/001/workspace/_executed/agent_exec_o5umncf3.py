import os,pandas as pd
from pathlib import Path
h=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'hospitals.csv'); tx=h[h.state.eq('TX')]
print('beds noninteger',sum(tx.beds.dropna()%1 != 0),'minmax',tx.beds.min(),tx.beds.max())
print('county names mismatches',tx.groupby('county_fips').county.nunique().gt(1).sum())