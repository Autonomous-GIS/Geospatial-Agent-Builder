import os, pandas as pd, geopandas as gpd, sqlite3, numpy as np
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); a=pd.read_csv(D/'acs_fl.csv',dtype='string'); g=gpd.read_file(D/'tracts_fl.gpkg')
inc=a.median_household_income_usd_est.isna(); pop=pd.to_numeric(a.total_population_est)
print('income missing',inc.sum(),'pop zero',int((pop==0).sum()),'missing income and popzero',int((inc&(pop==0)).sum()),'missing inc pop positive',int((inc&(pop>0)).sum()))
print('missing incomes positive examples',a.loc[inc&(pop>0),['GEOID','NAME','total_population_est','poverty_universe_est','below_poverty_est']].head(20).to_string(index=False))
print('zero total population examples',a.loc[pop==0,['GEOID','NAME','median_household_income_usd_est','poverty_universe_est','below_poverty_est']].head(12).to_string(index=False))
print('zero land',int((g.ALAND==0).sum()),'zero water',int((g.AWATER==0).sum()),'zero area projected',int((g.to_crs(5070).geometry.area==0).sum()))
# check codes / names tract labels
m=a.merge(g[['GEOID','STATEFP','COUNTYFP','TRACTCE','NAMELSAD']],on='GEOID')
expected_name=m.NAMELSAD + '; '
# parse raw ACS NAME: (tract label); county; Florida
print('name format null / mismatch pattern',int((~a.NAME.str.endswith('; Florida')).sum()))
# compare acs tract label to geometry NAMELSAD and county string grammar
tract_from_name=a.NAME.str.extract(r'^(Census Tract .+?); .+ County; Florida$')[0]
print('tract label mismatches',int((tract_from_name.to_numpy()!=m.NAMELSAD.to_numpy()).sum()), 'examples',m.loc[tract_from_name.to_numpy()!=m.NAMELSAD.to_numpy(),['GEOID','NAME','NAMELSAD']].head().to_dict('records'))
# gpkg metadata
con=sqlite3.connect(D/'tracts_fl.gpkg')
print('gpkg contents',pd.read_sql_query('select table_name,data_type,identifier,srs_id from gpkg_contents',con).to_dict('records'))
print('gpkg metadata tables',[x[0] for x in con.execute("select name from sqlite_master where type='table'").fetchall() if 'metadata' in x[0]])
con.close()
