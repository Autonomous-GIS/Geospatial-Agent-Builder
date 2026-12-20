import os,pandas as pd,geopandas as gpd,numpy as np
D=os.environ['AGENT_DATA_DIR']; a=pd.read_csv(os.path.join(D,'acs_fl.csv'),dtype={'GEOID':'string','state':'string','county':'string','tract':'string'}); g=gpd.read_file(os.path.join(D,'tracts_fl.gpkg'))
print('duplicates ACS',a.GEOID.duplicated().sum(),'geo',g.GEOID.duplicated().sum())
print('set diff ACS only',len(set(a.GEOID)-set(g.GEOID)),list(set(a.GEOID)-set(g.GEOID))[:30]); print('tract only',len(set(g.GEOID)-set(a.GEOID)),list(set(g.GEOID)-set(a.GEOID))[:30])
# bad ids consistency
for col, vals in [('state',a.GEOID.str[:2]),('county',a.GEOID.str[2:5]),('tract',a.GEOID.str[5:])]: print(col, (a[col]!=vals).sum(),a.loc[a[col]!=vals,['GEOID',col]].head(20).to_dict('records'))
print('geometry columns IDs malformed',((g.STATEFP+g.COUNTYFP+g.TRACTCE)!=g.GEOID).sum())
print('geom validity',g.geometry.is_valid.sum(),g.geometry.isna().sum(),g.geometry.is_empty.sum(),g.geom_type.value_counts().to_dict(),g.crs)
print('bounds',g.total_bounds,'ALAND zero',int((g.ALAND==0).sum()),'AWATER range',g.AWATER.min(),g.AWATER.max())
print('state counts g',g.STATEFP.value_counts().to_dict(),'county count',g.COUNTYFP.nunique())
# attributes numeric stats missing negatives fractional consistency
cols=['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']
print('missing',a[cols].isna().sum().to_dict()); print('negative', (a[cols]<0).sum().to_dict()); print('noninteger', {c:int(((a[c].dropna()%1)!=0).sum()) for c in cols}); print('poverty>universe',int((a.below_poverty_est>a.poverty_universe_est).sum()),'poverty universe > pop',int((a.poverty_universe_est>a.total_population_est).sum()))
print('stat ranges',a[cols].describe().to_string())