import pandas as pd, os
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); f=w/'pa_pm25_analysis.csv'; d=pd.read_csv(f)
print(d.head(3).to_string(index=False)); print('\nnull counts',d.isna().sum().to_dict()); print('scenarios',d.scenario.value_counts().to_dict());print('files',[(x.name,x.stat().st_size) for x in [f,w/'sampling_policy.md']])