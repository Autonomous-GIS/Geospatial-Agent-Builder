import os,pandas as pd
from pathlib import Path
h=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'hospitals.csv'); t=h[h.state.eq('TX')]
print('type',t.type.value_counts(dropna=False).to_dict())
print('name distinct',t.name.nunique(),t.name.value_counts().head(10).to_dict())
print('county discrepancies possible')
print('bounds records out of TX broad', ((t.longitude<-107)|(t.longitude>-93)| (t.latitude<25)|(t.latitude>37)).sum())
print('status by type')
print(pd.crosstab(t.type,t.status).to_string())