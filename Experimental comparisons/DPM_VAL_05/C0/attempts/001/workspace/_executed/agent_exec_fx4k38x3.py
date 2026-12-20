import os,pandas as pd,geopandas as gpd,numpy as np
D=os.environ['AGENT_DATA_DIR']; a=pd.read_csv(D+'/acs_tx.csv',dtype=str); t=gpd.read_file(D+'/tracts_tx.gpkg');
# standardized geoid join
h=t[(t.STATEFP=='48')&(t.COUNTYFP=='201')].copy(); aa=a[a.state.str.zfill(2)=='48'].copy()
print('H',len(h),'ACS tx',len(aa))
print('missing geometry geoid',len(set(h.GEOID)-set(aa.GEOID)), sorted(set(h.GEOID)-set(aa.GEOID))[:20])
print('extra ACS',len(set(aa.GEOID)-set(t.GEOID)), sorted(set(aa.GEOID)-set(t.GEOID))[:20])
ah=a[a.county.str.zfill(3)=='201']; print('Harris ACS unmatched from h',set(ah.GEOID)-set(h.GEOID))
print('geo codes mismatch fields', (ah.GEOID != ah.state.str.zfill(2)+ah.county.str.zfill(3)+ah.tract.str.zfill(6)).sum())
cols=['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']
for col in cols:
 x=pd.to_numeric(ah[col],errors='coerce'); print(col,'na',x.isna().sum(),'zeros',x.eq(0).sum(),'neg',x.lt(0).sum(),'min',x.min(),'max',x.max())
print('income null names/ids',ah[pd.to_numeric(ah.median_household_income_usd_est,errors='coerce').isna()][['NAME','GEOID']].to_string(index=False))
num=ah[cols].apply(pd.to_numeric,errors='coerce');
print('poverty below > universe', (num.below_poverty_est>num.poverty_universe_est).sum(), 'univ>pop', (num.poverty_universe_est>num.total_population_est).sum(), 'below negative', (num.below_poverty_est<0).sum())
print('population sum', num.total_population_est.sum(),'h pop sample')
