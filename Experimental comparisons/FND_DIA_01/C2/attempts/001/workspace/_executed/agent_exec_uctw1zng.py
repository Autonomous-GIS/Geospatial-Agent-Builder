import os, pandas as pd, geopandas as gpd
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR']); df=pd.read_csv(p/'acs_fl.csv',dtype=str)
print('counties unique',df[['state','county']].drop_duplicates().shape,'state',df.state.value_counts(dropna=False).to_dict())
mi=df[(df.state=='12')&(df.county=='086')]
print('Miami rows',len(mi)); print(mi.head(3).to_string(index=False)); print(mi.tail(3).to_string(index=False))
print('geoids duplicates all, mi',df.GEOID.duplicated().sum(),mi.GEOID.duplicated().sum())
for c in df.columns:
 print(c,'null',df[c].isna().sum(),'unique',df[c].nunique(),'examples',df[c].dropna().unique()[:5])
g=gpd.read_file(p/'tracts_fl.gpkg',layer='tracts',rows=5)
print('boundary cols',g.columns.tolist()); print(g.to_string(index=False)); print('crs',g.crs)
