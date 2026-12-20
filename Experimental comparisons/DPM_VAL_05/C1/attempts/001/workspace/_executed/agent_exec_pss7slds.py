import pandas as pd, geopandas as gpd, os, json, numpy as np
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR']); a=pd.read_csv(p/'acs_tx.csv',dtype={'GEOID':str,'state':str,'county':str,'tract':str}); a['GEOID']=a.GEOID.str.zfill(11)
g=gpd.read_file(p/'tracts_tx.gpkg',where="STATEFP = '48' AND COUNTYFP = '201'")
m=g.merge(a,on='GEOID',how='left',indicator=True,validate='one_to_one',suffixes=('','_acs'))
for c in ['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']:
 m[c]=pd.to_numeric(m[c],errors='coerce')
print(m['_merge'].value_counts().to_dict())
print('null',m[['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']].isna().sum().to_dict())
print('zero/negative denom',((m.poverty_universe_est<=0)|m.poverty_universe_est.isna()).sum(),'below > denom',(m.below_poverty_est>m.poverty_universe_est).sum())
print('pop below universe', (m.poverty_universe_est>m.total_population_est).sum(),'income <=0',(m.median_household_income_usd_est<=0).sum())
print('income unavailable geos',m.loc[m.median_household_income_usd_est.isna(),'GEOID'].tolist())
print('ALAND sum km2',m.ALAND.sum()/1e6,'area zero',(m.ALAND<=0).sum(),'population',m.total_population_est.sum())
print('pop miss',m.loc[m.total_population_est.isna(),'GEOID'].tolist())
# county geometry intersection and extents
c=json.load(open(p/'counties.geojson')); cf=next(x for x in c['features'] if x['properties'].get('GEOID')=='48201');print('county props',cf['properties'], 'geomtype',cf['geometry']['type'])
