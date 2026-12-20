import os, pandas as pd, sqlite3
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']); con=sqlite3.connect(r/'tracts_wa.gpkg')
print(pd.read_sql('pragma table_info(tracts)',con).to_string(index=False))
g=pd.read_sql('select * from tracts limit 5',con); print(g.drop(columns='geom').to_string(index=False)); print('geo count',pd.read_sql('select count(*) n from tracts',con))
d=pd.read_csv(r/'acs_wa.csv')
print('missing\n',d.isna().sum().to_string())
print('county values',d.groupby(['county','NAME']).size().shape, d.county.value_counts().head(15).to_dict())
print('GEOID type', d.GEOID.dtype, 'dupes',d.GEOID.duplicated().sum())
print('est summary')
print(d[['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']].describe(percentiles=[.01,.5,.99]).to_string())
print('negative', (d.select_dtypes('number')<0).sum().to_dict())
print('King rows',d[d.county.eq(33)].shape)
print(d[d.county.eq(33)].head().to_string(index=False))