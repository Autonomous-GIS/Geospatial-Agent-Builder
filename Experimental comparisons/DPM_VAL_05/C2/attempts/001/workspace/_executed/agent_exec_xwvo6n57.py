import geopandas as gpd, pandas as pd, numpy as np, os
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); t=gpd.read_file(D/'tracts_tx.gpkg',layer='tracts'); a=pd.read_csv(D/'acs_tx.csv',dtype=str,keep_default_na=False); counties=gpd.read_file(D/'counties.geojson')
th=t[(t.STATEFP=='48')&(t.COUNTYFP=='201')].copy(); ah=a[(a.state=='48')&(a.county=='201')].copy()
for c in ['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']:
 ah[c]=pd.to_numeric(ah[c].replace('',np.nan),errors='coerce')
m=th.merge(ah,on='GEOID',how='outer',validate='one_to_one',indicator=True,suffixes=('_geo','_acs'))
for c in ['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']:
 m[c]=pd.to_numeric(m[c],errors='coerce')
m['usable']=(m['_merge']=='both') & m.median_household_income_usd_est.notna() & m.poverty_universe_est.gt(0) & m.below_poverty_est.notna() & (m.below_poverty_est<=m.poverty_universe_est) & m.median_household_income_usd_est.ge(0)
print('geos',len(th),'acs',len(ah),'merge',m._merge.value_counts().to_dict(),'usable',m.usable.sum())
for label,sub in [('all',m),('usable',m[m.usable]),('excluded',m[~m.usable])]:
 print(label,'n',len(sub),'pop',sub.total_population_est.sum(),'poverty universe',sub.poverty_universe_est.sum(),'below',sub.below_poverty_est.sum(),'ALAND',sub.ALAND.sum(),'area km2',sub.ALAND.sum()/1e6)
print('pop coverage',m[m.usable].total_population_est.sum()/m.total_population_est.sum())
print('pov universe coverage',m[m.usable].poverty_universe_est.sum()/m.poverty_universe_est.sum())
print('land coverage',m[m.usable].ALAND.sum()/m.ALAND.sum())
print('county estimates total pop',m.total_population_est.sum())
print('excl reasons',m.loc[~m.usable,['GEOID','median_household_income_usd_est','poverty_universe_est','total_population_est','ALAND']].to_string(index=False))
print('zero pop',m.total_population_est.eq(0).sum(), 'universezero',m.poverty_universe_est.eq(0).sum())
# county boundary spatial comparisons
harris=counties[counties.GEOID=='48201'].to_crs(5070)
tracts=th.to_crs(5070)
print('valid?',th.geometry.is_valid.all(),harris.geometry.is_valid.all())
union=tracts.geometry.union_all(); county=harris.geometry.iloc[0]
print('county area km2',county.area/1e6, 'tract union area',union.area/1e6,'intersection ratio county',union.intersection(county).area/county.area,'tract outside area',union.difference(county).area/1e6)
print('geometry count bounds',th.total_bounds)
