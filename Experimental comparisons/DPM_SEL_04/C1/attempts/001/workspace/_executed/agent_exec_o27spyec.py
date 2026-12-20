import pandas as pd, geopandas as gpd, os
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(p/'acs_wa.csv',dtype=str,keep_default_na=False); k=d[d.county.eq('033')].copy()
for c in ['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']:
 k[c+'_n']=pd.to_numeric(k[c],errors='coerce')
print('blank income rows')
print(k[k.median_household_income_usd_est.str.strip().eq('')][['GEOID','NAME','total_population_est','poverty_universe_est','below_poverty_est']].to_string(index=False))
print('income zero pop rows')
print(k[k.total_population_est_n.eq(0)][['GEOID','NAME','total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']].to_string(index=False))
print('king zero population count',k.total_population_est_n.eq(0).sum())
g=gpd.read_file(p/'tracts_wa.gpkg'); kg=g[g.COUNTYFP.eq('033')]
print('geo King',len(kg),kg.GEOID.nunique()); print('tract sets difference geo-acsd',len(set(kg.GEOID)-set(k.GEOID)),len(set(k.GEOID)-set(kg.GEOID)))
print('total pop',k.total_population_est_n.sum(),'income nonblank',k.median_household_income_usd_est.str.strip().ne('').sum(),'with population >0 income available', (k.median_household_income_usd_est.str.strip().ne('') & k.total_population_est_n.gt(0)).sum(), 'pop sum',k.loc[k.median_household_income_usd_est.str.strip().ne('') & k.total_population_est_n.gt(0),'total_population_est_n'].sum())
print('no income pop total',k.loc[k.median_household_income_usd_est.str.strip().eq(''),'total_population_est_n'].sum())
