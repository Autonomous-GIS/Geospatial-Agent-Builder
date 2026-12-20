import pandas as pd, geopandas as gpd, os
D=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(os.path.join(D,'hospitals.csv')); a=pd.read_csv(os.path.join(D,'acs_wa.csv'),dtype={'GEOID':str}); g=gpd.read_file(os.path.join(D,'tracts_wa.gpkg'),ignore_geometry=True)
print('states',h.state.value_counts().head(10).to_dict()); print('statuses',h.status.value_counts(dropna=False).to_dict()); print('WA state/status',h[h.state.eq('WA')].status.value_counts(dropna=False).to_dict());
print('King ACS',a[a.county.eq(33)&a.state.eq(53)].shape); k=a[a.county.eq(33)&a.state.eq(53)].copy(); k['rate']=k.below_poverty_est/k.poverty_universe_est
print('rates',k.rate.describe(percentiles=[.25,.5,.75]).to_dict(), 'invalid',k.rate.isna().sum(),'zero denominator',(k.poverty_universe_est==0).sum()); med=k.rate.median(); print('med',med,'<',sum(k.rate<med),'>=',sum(k.rate>=med),'equal',sum(k.rate==med));
print('tract GEOID types',g.GEOID.head(),g.STATEFP.unique()[:5],g[g.COUNTYFP=='033'].shape)