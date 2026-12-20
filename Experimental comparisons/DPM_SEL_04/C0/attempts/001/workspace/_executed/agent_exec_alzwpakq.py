import os,pandas as pd,sqlite3
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(r/'acs_wa.csv'); g=pd.read_sql('select GEOID,STATEFP,COUNTYFP,TRACTCE,NAME,NAMELSAD,ALAND,AWATER from tracts',sqlite3.connect(r/'tracts_wa.gpkg'))
d['GEOID']=d.GEOID.astype(str); g['GEOID']=g.GEOID.astype(str)
m=d.merge(g,on='GEOID',how='outer',suffixes=('_acs','_geo'),indicator=True)
print(m['_merge'].value_counts().to_dict())
k=m[(m.STATEFP=='53')&(m.COUNTYFP=='033')]
print('king',len(k),'missing income',k.median_household_income_usd_est.isna().sum(),'zero pop', (k.total_population_est==0).sum())
print(k[k.median_household_income_usd_est.isna()][['GEOID','NAME_acs','total_population_est','poverty_universe_est','below_poverty_est']].to_string(index=False))
print('zero pop King',k[k.total_population_est==0][['GEOID','NAME_acs','median_household_income_usd_est','poverty_universe_est']].to_string(index=False))
print('pop eligible known income all',k[k.median_household_income_usd_est.notna()].total_population_est.sum(), 'total', k.total_population_est.sum())