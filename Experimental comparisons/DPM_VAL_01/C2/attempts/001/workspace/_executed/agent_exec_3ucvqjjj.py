import os,pathlib,pandas as pd,geopandas as gpd,numpy as np,re,json,collections
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); a=pd.read_csv(root/'acs_fl.csv',dtype='string'); g=gpd.read_file(root/'tracts_fl.gpkg',layer='tracts')
A=set(a.GEOID.dropna()); G=set(g.GEOID.dropna())
print('unmatched attrs',len(A-G),sorted(A-G)[:20]);print('unmatched geom',len(G-A),sorted(G-A)[:20])
# leading segment compare to boundary formal name
left=a.NAME.str.split(';').str[0].str.strip(); right=g.set_index('GEOID').reindex(a.GEOID)['NAMELSAD']
print('tract name mismatch',int((left!=right).sum()),'samples',pd.DataFrame({'id':a.GEOID,'csv':left,'boundary':right}).loc[left!=right].head().to_dict('records'))
# COUNTYFP consistency within key uses county
print('csv county vs geog county',int((a.county != g.set_index('GEOID').reindex(a.GEOID).COUNTYFP).sum()))
# county-frequency missing income
m=a[a.median_household_income_usd_est.isna()].copy(); print('missing income by county',m.groupby('county').size().sort_values(ascending=False).head(20).to_dict(),'county count',m.county.nunique())
print('missing income county rate', (m.groupby('county').size()/a.groupby('county').size()).sort_values(ascending=False).head(12).to_dict())
# quality numerical candidate relationships
v={c:pd.to_numeric(a[c],errors='coerce') for c in ['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']}
for rule,mask in [('below > poverty universe',v['below_poverty_est']>v['poverty_universe_est']),('poverty universe > total population',v['poverty_universe_est']>v['total_population_est']),('below > total pop',v['below_poverty_est']>v['total_population_est']),('poverty universe=0 and below>0',(v['poverty_universe_est']==0)&(v['below_poverty_est']>0)),('positive pop but zero poverty universe',(v['total_population_est']>0)&(v['poverty_universe_est']==0)),('zero pop but positive poverty universe',(v['total_population_est']==0)&(v['poverty_universe_est']>0))]:
 print(rule,int(mask.sum()),a.loc[mask,['GEOID','NAME','total_population_est','poverty_universe_est','below_poverty_est']].head(10).to_dict('records'))
# duplicates in full rows
print('full duplicate rows',a.duplicated().sum())
# COUNTYFP count table, null income geographic concentration perhaps groups
print('county number geometry/attrs',a.county.nunique(),g.COUNTYFP.nunique())
print('CSV county distinct missing etc',sorted(a.county.unique())[:3], sorted(a.county.unique())[-3:])
# names structure
parts=a.NAME.str.split(';',expand=True); print('name segment counts',parts.shape, 'invalid format',int(parts.shape[1]!=3 or parts.isna().any(axis=None)))
print('name state segment unique',parts[2].str.strip().value_counts().to_dict(),'county naming examples',parts[1].str.strip().value_counts().head(10).to_dict())
