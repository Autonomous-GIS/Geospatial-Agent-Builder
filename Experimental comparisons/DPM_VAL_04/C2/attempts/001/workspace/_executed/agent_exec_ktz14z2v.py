import os, geopandas as gpd, pandas as pd, numpy as np
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
g=gpd.read_file(base/'tracts_az.gpkg',layer='tracts')
a=pd.read_csv(base/'acs_az.csv',dtype={'GEOID':str,'STATEFP':str,'COUNTYFP':str,'state':str,'county':str,'tract':str})
p=g[(g.STATEFP=='04')&(g.COUNTYFP=='021')].copy()
print('spatial',len(p),'geoid unique',p.GEOID.nunique(),'CRS',p.crs,'total ALAND',p.ALAND.sum())
print('county fips totals by NAME',p.NAMELSAD.value_counts().head())
m=p.merge(a,on='GEOID',how='outer',indicator=True,suffixes=('_geo','_acs'))
print(m._merge.value_counts().to_dict(), 'joined county',m.county.value_counts(dropna=False).to_dict())
print('geo valid',p.geometry.is_valid.sum(),'empty',p.geometry.is_empty.sum(),'null',p.geometry.isna().sum())
# exact Pinal
x=p.merge(a[a.county=='021'],on='GEOID',how='left',indicator=True,suffixes=('_geo','_acs'))
print('counts',len(x),'income NA',x.median_household_income_usd_est.isna().sum(),'popzero',sum(x.total_population_est==0),'pop',x.total_population_est.sum())
print('missing rows')
print(x.loc[x.median_household_income_usd_est.isna(),['GEOID','NAME_geo','NAME_acs','total_population_est','poverty_universe_est','ALAND','_merge']].to_string(index=False))
print('zero-pop')
print(x[x.total_population_est==0][['GEOID','NAME_geo','median_household_income_usd_est','ALAND']].to_string(index=False))
