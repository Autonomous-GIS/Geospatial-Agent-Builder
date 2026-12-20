import os,pandas as pd,csv,json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=pd.read_csv(w/'capacity_account.csv');print(d.record_type.value_counts().to_dict()); print(d.tail(1).T.to_string()); print((w/'decision_note.md').read_text())
h=pd.read_csv(os.environ['AGENT_DATA_DIR']+'/hospitals.csv'); pa=h[h.state=='PA']; print('name unique',pa.name.nunique(),pa.name.value_counts().head(6).to_dict()); print('county text/fips among mismatches?')
