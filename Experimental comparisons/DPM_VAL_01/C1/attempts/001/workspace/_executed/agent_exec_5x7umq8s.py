import os, pandas as pd, geopandas as gpd, numpy as np
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); a=pd.read_csv(D/'acs_fl.csv',dtype='string'); g=gpd.read_file(D/'tracts_fl.gpkg')
numcols=['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']
for c in numcols: a[c+'_n']=pd.to_numeric(a[c],errors='coerce')
print('missing vals',a[numcols].isna().sum().to_dict())
print('numeric invalid', {c:int((a[c].notna() & a[c+'_n'].isna()).sum()) for c in numcols})
print('numeric stats',a[[c+'_n' for c in numcols]].describe().to_dict())
print('duplicates',a.GEOID.duplicated(keep=False).sum(),g.GEOID.duplicated(keep=False).sum())
print('id lengths',a.GEOID.str.len().value_counts().to_dict(),g.GEOID.str.len().value_counts().to_dict())
print('states',a.state.value_counts().to_dict(),g.STATEFP.value_counts().to_dict())
print('GEOID formula inconsistency',int((a.GEOID != a.state+a.county+a.tract).sum()), int((g.GEOID != g.STATEFP+g.COUNTYFP+g.TRACTCE).sum()))
print('set differences',len(set(a.GEOID)-set(g.GEOID)),len(set(g.GEOID)-set(a.GEOID)))
m=a.merge(g[['GEOID','STATEFP','COUNTYFP','TRACTCE','NAME','NAMELSAD']],on='GEOID',how='outer',indicator=True,suffixes=('_acs','_geo'))
print('merge',m._merge.value_counts().to_dict())
for c1,c2 in [('state','STATEFP'),('county','COUNTYFP'),('tract','TRACTCE')]:
 print(c1,'mismatch',int((m[c1]!=m[c2]).sum()),m.loc[m[c1]!=m[c2],['GEOID',c1,c2]].head(5).to_dict('records'))
print('name mismatch',int((m.NAME_acs!=m.NAME_geo).sum()),m.loc[m.NAME_acs!=m.NAME_geo,['GEOID','NAME_acs','NAME_geo','NAMELSAD']].head(10).to_dict('records'))
for x,y in [('below_poverty_est_n','poverty_universe_est_n'),('poverty_universe_est_n','total_population_est_n')]:
 mask=a[x]>a[y]; print(x,'>',y,int(mask.sum()),a.loc[mask,['GEOID',x,y]].head(10).to_dict('records'))
print('negative', {c:int((a[c+'_n']<0).sum()) for c in numcols})
print('zero', {c:int((a[c+'_n']==0).sum()) for c in numcols})
