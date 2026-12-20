import pandas as pd, json, os
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
for f in ['hospitals.csv','county_population.csv']:
 d=pd.read_csv(p/f)
 print('\n',f, d.shape, d.dtypes.to_dict(), '\n', d.head(5).to_string(index=False))
 print('nulls',d.isna().sum().to_dict())
 if f=='hospitals.csv':
  for c in d.columns:
   if d[c].nunique(dropna=False)<30: print(c,d[c].value_counts(dropna=False).to_dict())
