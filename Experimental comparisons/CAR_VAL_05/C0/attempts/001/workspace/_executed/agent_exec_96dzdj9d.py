import os, pandas as pd
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
csv=pd.read_csv(ws/'map_data.csv')
print(csv.head(5).to_string(index=False))
print('bytes',[(p.name,p.stat().st_size) for p in [ws/'map.png',ws/'map_data.csv',ws/'analysis.py']])
print('site count unique',csv.site_id.nunique(), 'county matches',csv.county_match.value_counts().to_dict())
