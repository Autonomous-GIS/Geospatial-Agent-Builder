# Inspect zero denominator / invalid and join, plus input schemas details
import os,pandas as pd
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
a=pd.read_csv(p/'acs_pa.csv',dtype={'GEOID':str,'state':str,'county':str})
c=a[(a.state=='42')&(a.county=='027')]
print(c[c.poverty_universe_est==0].to_string(index=False))