import os,pathlib,pandas as pd,geopandas as gpd,numpy as np
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); a=pd.read_csv(root/'acs_fl.csv',dtype='string'); g=gpd.read_file(root/'tracts_fl.gpkg',layer='tracts')
lookup=g.set_index('GEOID'); b=lookup.reindex(a.GEOID)
left=a.NAME.str.split(';').str[0].str.strip().reset_index(drop=True); right=b.NAMELSAD.reset_index(drop=True)
mis=left.ne(right); print('tract name mismatch',int(mis.sum()),'samples',pd.DataFrame({'id':a.GEOID,'csv':left,'boundary':right}).loc[mis].head().to_dict('records'))
print('county code mismatch',int((a.county.reset_index(drop=True)!=b.COUNTYFP.reset_index(drop=True)).sum()))
m=a[a.median_household_income_usd_est.isna()].copy(); print('missing income by county',m.groupby('county').size().sort_values(ascending=False).head(20).to_dict(),'county count',m.county.nunique())
print('missing income rate by county', (m.groupby('county').size()/a.groupby('county').size()).sort_values(ascending=False).head(12).to_dict())
v={c:pd.to_numeric(a[c],errors='coerce') for c in ['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']}
for rule,mask in [('below > poverty universe',v['below_poverty_est']>v['poverty_universe_est']),('poverty universe > total population',v['poverty_universe_est']>v['total_population_est']),('below > total pop',v['below_poverty_est']>v['total_population_est']),('poverty universe=0 and below>0',(v['poverty_universe_est']==0)&(v['below_poverty_est']>0)),('positive pop but zero poverty universe',(v['total_population_est']>0)&(v['poverty_universe_est']==0)),('zero pop but positive poverty universe',(v['total_population_est']==0)&(v['poverty_universe_est']>0))]:
 print(rule,int(mask.sum()),a.loc[mask,['GEOID','NAME','total_population_est','poverty_universe_est','below_poverty_est']].head(10).to_dict('records'))
print('full duplicate rows',a.duplicated().sum()); print('county nums',a.county.nunique(),g.COUNTYFP.nunique())
parts=a.NAME.str.split(';',expand=True); print('segments',parts.shape,'invalid rows',int(parts.isna().any(axis=1).sum()),'state labels',parts[2].str.strip().value_counts().to_dict())
print('county labels examples',parts[1].str.strip().value_counts().head(10).to_dict())
