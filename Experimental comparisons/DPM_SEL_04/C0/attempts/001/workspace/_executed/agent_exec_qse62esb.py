import os, pandas as pd, sqlite3
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(r/'acs_wa.csv'); g=pd.read_sql('select GEOID,STATEFP,COUNTYFP,TRACTCE,NAMELSAD,ALAND,AWATER from tracts',sqlite3.connect(r/'tracts_wa.gpkg'))
d['GEOID']=d.GEOID.astype(str);g['GEOID']=g.GEOID.astype(str)
m=d.merge(g,on='GEOID',suffixes=('_acs','_geo'))
k=m[m.COUNTYFP.eq('033')]
print(k[k.median_household_income_usd_est.isna()][['GEOID','NAME_acs','total_population_est']].to_string(index=False))
print('eligible IDs count',len(k)-k.median_household_income_usd_est.isna().sum())
