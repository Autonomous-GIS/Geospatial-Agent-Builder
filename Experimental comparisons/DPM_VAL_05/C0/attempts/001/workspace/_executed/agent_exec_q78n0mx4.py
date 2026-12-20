import os,pandas as pd, geopandas as gpd, numpy as np
D=os.environ['AGENT_DATA_DIR']; a=pd.read_csv(D+'/acs_tx.csv',dtype={'GEOID':str,'state':str,'county':str,'tract':str}); t=gpd.read_file(D+'/tracts_tx.gpkg'); c=gpd.read_file(D+'/counties.geojson')
print('counts acs',len(a),'unique GEOID',a.GEOID.nunique(),'null geoid',a.GEOID.isna().sum(),'duplicates',a.GEOID.duplicated().sum())
print('counties cols vals relevant')
for col in c.columns:
 print(col, c[col].head(2).tolist())
print('harris county features',c[c.astype(str).apply(lambda x:x.str.contains('Harris',case=False,na=False)).any(axis=1)].drop(columns='geometry').to_string(index=False))
print('tract county 201',len(t[t.COUNTYFP=='201']), t[t.COUNTYFP=='201'].GEOID.nunique())
print('acs Harris by county code',a[a['county'].astype(str).str.zfill(3)=='201'].shape)
print('acs nulls',a.isna().sum().to_dict())
print('types',a.dtypes.to_dict())
print('tract geoid dtype and examples',t.GEOID.dtype,t.GEOID.head().tolist())