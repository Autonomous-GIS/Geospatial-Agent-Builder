import os,pandas as pd
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE'])
for f in ['tract_accounts.csv','county_reconciliation.csv']:
 d=pd.read_csv(W/f); print(f,len(d),d.columns.tolist()); print(d.head(2).to_string(index=False))
