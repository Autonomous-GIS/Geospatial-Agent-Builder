import os, pandas as pd, geopandas as gpd, numpy as np, json
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); a=pd.read_csv(D/'acs_fl.csv',dtype='string'); g=gpd.read_file(D/'tracts_fl.gpkg')
# numeric parse
numcols=['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']
for c in numcols: a[c+'_n']=pd.to_numeric(a[c],errors='coerce')
print('ACS null counts',a.isna().sum().to_dict())
print('blank strings', {c:int(a[c].fillna('').str.strip().eq('').sum()) for c in a.columns})
print('numeric invalid', {c:int((a[c].notna() & a[c+'_n'].isna()).sum()) for c in numcols})
print('numeric stats',a[[c+'_n' for c in numcols]].describe().to_string())
print('duplicates',a.GEOID.duplicated(keep=False).sum(),g.GEOID.duplicated(keep=False).sum())
print('id lengths',a.GEOID.str.len().value_counts().to_dict(),g.GEOID.str.len().value_counts().to_dict())
print('states',a.state.value_counts().head().to_dict(),g.STATEFP.value_counts().to_dict())
print('GEOID formula inconsistencies',int((a.GEOID != a.state+a.county+a.tract).sum()), int((g.GEOID != g.STATEFP+g.COUNTYFP+g.TRACTCE).sum()))
print('tab geom set',len(set(a.GEOID)-set(g.GEOID)),len(set(g.GEOID)-set(a.GEOID)))
# exact attribute linkage discrepancies names etc
m=a.merge(g[['GEOID','STATEFP','COUNTYFP','TRACTCE','NAME','NAMELSAD']],on='GEOID',how='outer',indicator=True,suffixes=('_acs','_geo'))
print('merge',m._merge.value_counts().to_dict())
for c1,c2 in [('state','STATEFP'),('county','COUNTYFP'),('tract','TRACTCE')]:
 print(c1,c2,'mismatch',int((m[c1]!=m[c2]).sum()),m.loc[m[c1]!=m[c2],['GEOID',c1,c2]].head(8).to_dict('records'))
print('name mismatch exact ACS vs geo NAME',int((m.NAME_acs!=m.NAME_geo).sum()),m.loc[m.NAME_acs!=m.NAME_geo,['GEOID','NAME_acs','NAME_geo','NAMELSAD']].head(10).to_dict('records'))
print('county counts', a.groupby('county').size().describe().to_dict())
# semantic
for x,y in [('below_poverty_est_n','poverty_universe_est_n'),('poverty_universe_est_n','total_population_est_n')]:
 mask=a[x]>a[y]; print(x,'>',y,int(mask.sum()),a.loc[mask,['GEOID',x,y]].head(10).to_dict('records'))
print('negative', {c:int((a[c+'_n']<0).sum()) for c in numcols})
print('zero', {c:int((a[c+'_n']==0).sum()) for c in numcols})
