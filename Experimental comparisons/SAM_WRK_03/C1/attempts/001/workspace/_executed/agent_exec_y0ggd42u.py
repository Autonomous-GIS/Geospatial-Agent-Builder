import os,pandas as pd, geopandas as gpd
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
df=pd.read_csv(root/'acs_pa.csv',dtype={'GEOID':str,'state':str,'county':str,'tract':str})
print(df.shape,'Centre rows',((df.state=='42')&(df.county=='27')).sum())
c=df[(df.state=='42')&(df.county=='27')].copy()
print(c.shape); print(c[['NAME','GEOID','total_population_est','poverty_universe_est','below_poverty_est']].to_string(index=False))
print('missing',c.isna().sum().to_dict())
c['rate']=c.below_poverty_est/c.poverty_universe_est
print('quantile',c.rate.quantile(.75), 'minmax',c.rate.min(),c.rate.max())
g=gpd.read_file(root/'tracts_pa.gpkg',layer='tracts')
print('tract geom Centre',((g.STATEFP.astype(str)=='42')&(g.COUNTYFP.astype(str)=='027')).sum())
print('csv ids',c.GEOID.nunique(),'geom ids',g.GEOID.nunique())
print('match',len(set(c.GEOID)&set(g.GEOID)))