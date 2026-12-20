import os,pandas as pd,geopandas as gpd
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
a=pd.read_csv(p/'acs_tx.csv',dtype={'GEOID':str,'state':str,'county':str,'tract':str})
a['GEOID']=a.GEOID.str.zfill(11)
h=a[a.GEOID.str.startswith('48201')].copy()
print('Harris ACS',h.shape,'geoid unique',h.GEOID.nunique(),'dups',h.GEOID.duplicated().sum())
print(h[['NAME','total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est','state','county','tract','GEOID']].head(10).to_string(index=False))
print('null counts',h.isna().sum().to_dict())
g=gpd.read_file(p/'tracts_tx.gpkg',where="COUNTYFP = '201' AND STATEFP = '48'")
print('geometry Harris',g.shape, 'unique',g.GEOID.nunique(),'GEOID lens',g.GEOID.str.len().value_counts().to_dict())
print(g[['GEOID','ALAND','AWATER']].head())
# counties matching
import json
c=json.load(open(p/'counties.geojson'))
print([f['properties'] for f in c['features'] if f['properties'].get('GEOID')=='48201'])