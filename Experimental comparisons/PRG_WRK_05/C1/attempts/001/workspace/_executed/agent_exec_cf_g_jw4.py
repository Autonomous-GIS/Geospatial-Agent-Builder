import os,pandas as pd,geopandas as gpd
from pathlib import Path
b=Path(os.environ['AGENT_DATA_DIR'])
a=pd.read_csv(b/'acs_tx.csv',dtype={'GEOID':str,'state':str,'county':str})
print('ACS rows',len(a),'GEOID missing/dup',a.GEOID.isna().sum(),a.GEOID.duplicated().sum())
print(a[a.GEOID.str.startswith('48453')][['NAME','GEOID','total_population_est','poverty_universe_est','below_poverty_est']].to_string(index=False))
h=pd.read_csv(b/'hospitals.csv')
print('\nhospital rows',len(h),'states',h.state.nunique(),'status',h.status.value_counts(dropna=False).to_dict(),'TX',sum(h.state.eq('TX')))
print(h[h.state.eq('TX')].groupby(['county_fips','county','status']).size().to_string())
t=gpd.read_file(b/'tracts_tx.gpkg')
print('\ntract count',len(t),'cols',t.columns.tolist(),'crs',t.crs)
print(t.drop(columns='geometry').dtypes.to_string())
print(t[t.astype(str).apply(lambda x:x.str.contains('48453').any(),axis=1)].head().drop(columns='geometry').to_string(index=False))
