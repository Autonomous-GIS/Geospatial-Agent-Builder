import os,pathlib,pandas as pd,geopandas as gpd,re
r=pathlib.Path(os.environ['AGENT_DATA_DIR']); a=pd.read_csv(r/'acs_az.csv',dtype='string'); g=gpd.read_file(r/'tracts_az.gpkg'); p=a[a.county=='021'].copy(); pg=g[g.COUNTYFP=='021'].copy()
nums={c:pd.to_numeric(p[c],errors='coerce') for c in ['total_population_est','poverty_universe_est','below_poverty_est']}
viol=((nums['below_poverty_est']>nums['poverty_universe_est']) | (nums['poverty_universe_est']>nums['total_population_est']))
print('bounds violations',int(viol.sum()),'income missing rows',p.loc[p.median_household_income_usd_est.isna(),['GEOID','NAME']].to_dict('records'))
print('zeros universe',p.loc[nums['poverty_universe_est'].eq(0),['GEOID','NAME','total_population_est','poverty_universe_est','below_poverty_est']].to_dict('records'))
print('invalid/empty geom',int((~pg.geometry.is_valid).sum()),int(pg.geometry.is_empty.sum()),int(pg.geometry.isna().sum()),'CRS',pg.crs,'dups',pg.GEOID.duplicated().sum())
print('TRACTCE alignment count', int((pg.TRACTCE==pg.GEOID.str[-6:]).sum()), len(pg))
print('GEOIDFQ valid',int((pg.GEOIDFQ=='1400000US'+pg.GEOID).sum()))
print('ACS count duplicate composite',int(a.duplicated(['state','county','tract']).sum()),'unique GEOID',a.GEOID.nunique())
print('GEOID split ACS',int((a.state+a.county+a.tract==a.GEOID).sum()))
print('county labels mismatch Pinal',p.NAME.str.contains('Pinal County',regex=False).sum(),len(p))