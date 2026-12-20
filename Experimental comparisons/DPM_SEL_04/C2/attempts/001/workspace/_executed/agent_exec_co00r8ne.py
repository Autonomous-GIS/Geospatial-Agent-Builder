import os, pandas as pd, geopandas as gpd
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(base/'acs_wa.csv',dtype='string'); g=gpd.read_file(base/'tracts_wa.gpkg',layer='tracts')
k=d[d.county.eq('033')].copy(); kg=g[g.COUNTYFP.eq('033')].copy()
for c in ['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']:
 k[c+'_num']=pd.to_numeric(k[c],errors='coerce')
print('king dims',len(k), 'null income',k.median_household_income_usd_est_num.isna().sum())
print('null rows')
print(k[k.median_household_income_usd_est_num.isna()][['GEOID','NAME','total_population_est','poverty_universe_est','below_poverty_est']].to_string(index=False))
print('250001 count',sum(k.median_household_income_usd_est_num.eq(250001)))
print('topcoded rows',k.loc[k.median_household_income_usd_est_num.eq(250001),['GEOID','NAME','total_population_est']].to_string(index=False))
print('population total',k.total_population_est_num.sum())
for name,sel in [('income available',k.median_household_income_usd_est_num.notna()),('available excluding 250001',k.median_household_income_usd_est_num.notna() & ~k.median_household_income_usd_est_num.eq(250001))]:
 print(name, 'tracts',sel.sum(),'pop',k.loc[sel,'total_population_est_num'].sum())
print('expected geo unique/count',kg.GEOID.nunique(),len(kg),'geometry null empty invalid',kg.geometry.isna().sum(),kg.geometry.is_empty.sum(),kg.geometry.is_valid.eq(False).sum())
print('csv King geoid duplicates',k.GEOID.duplicated().sum(),'left missing',len(set(kg.GEOID)-set(k.GEOID)),'csv-only',len(set(k.GEOID)-set(kg.GEOID)))
print('zero pop income-null',k[k.total_population_est_num.eq(0) & k.median_household_income_usd_est_num.isna()][['GEOID','NAME','poverty_universe_est']].to_string(index=False))
print('zero pop total',sum(k.total_population_est_num.eq(0)))
