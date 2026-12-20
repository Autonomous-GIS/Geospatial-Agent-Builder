import os,pandas as pd
from pathlib import Path
o=Path(os.environ['AGENT_WORKSPACE'])
for f in ['regional_change.csv','comparison_support.csv']:
 d=pd.read_csv(o/f);print(f,d.shape,d.columns.tolist());print('nulls',d.isna().sum().to_dict())
print('files',[(p.name,p.stat().st_size) for p in o.iterdir() if p.is_file() and p.name in ['regional_change.csv','comparison_support.csv','workflow.md']])
r=pd.read_csv(o/'regional_change.csv');p=r[r.method.str.startswith('Primary')];print(p[['state','mean_2023_ug_m3','mean_2024_ug_m3','change_2024_minus_2023_ug_m3','percent_change']].to_string(index=False))