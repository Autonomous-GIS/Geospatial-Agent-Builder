import pandas as pd, geopandas as gpd, os, numpy as np
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
a=pd.read_csv(p/'acs_wa.csv', dtype={'GEOID':str})
g=gpd.read_file(p/'tracts_wa.gpkg', columns=['GEOID','INTPTLAT','COUNTYFP','STATEFP'])
print('acs',a.shape,a.GEOID.nunique(),a.dtypes.to_dict())
print('geo',g.shape,g.GEOID.nunique(), g.dtypes.to_dict())
k=a[a.GEOID.str.startswith('53033')].copy(); kg=g[g.GEOID.str.startswith('53033')].copy()
print('King records',len(k), 'geo',len(kg))
print(k[['NAME','GEOID','county']].head().to_string(index=False))
print('duplicate geoid acs',k.GEOID.duplicated().sum(),'geo',kg.GEOID.duplicated().sum())
m=k.merge(kg[['GEOID','INTPTLAT']],on='GEOID',how='outer',indicator=True)
print(m._merge.value_counts(), '\nmissing fields\n', k.isna().sum().to_dict())
print('lat types range',kg.INTPTLAT.min(), kg.INTPTLAT.max())
