import pandas as pd, geopandas as gpd, os
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(p/'acs_wa.csv',dtype=str,keep_default_na=False)
k=d[d.county.eq('033')]
print('King rows',len(k),'geoid unique',k.GEOID.nunique()); print(k.head(10).to_string(index=False)); print('tail');print(k.tail(10).to_string(index=False))
for c in d.columns:
 print('\n',c, 'empty', (d[c].str.strip()=='').sum(), 'unique',d[c].nunique(), 'examples', d[c].value_counts().head(12).to_dict())
