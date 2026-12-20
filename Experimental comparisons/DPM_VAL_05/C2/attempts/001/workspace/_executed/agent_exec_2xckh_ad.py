import pandas as pd, geopandas as gpd,os,numpy as np
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); t=gpd.read_file(D/'tracts_tx.gpkg',layer='tracts'); a=pd.read_csv(D/'acs_tx.csv',dtype=str,keep_default_na=False)
th=t[(t.STATEFP=='48')&(t.COUNTYFP=='201')].copy(); ah=a[(a.state=='48')&(a.county=='201')].copy()
for c in ['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']:
 s=pd.to_numeric(ah[c].replace('',np.nan),errors='coerce')
 print(c,'null',s.isna().sum(),'min',s.min(),'max',s.max(),'negative',int((s<0).sum()),'zeros',int((s==0).sum()),'negvalues',s[s<0].value_counts().head().to_dict())
print('tract only',len(set(th.GEOID)-set(ah.GEOID)),sorted(set(th.GEOID)-set(ah.GEOID))[:30])
print('ACS only',len(set(ah.GEOID)-set(th.GEOID)),sorted(set(ah.GEOID)-set(th.GEOID))[:30])
# values where estimates possibly invalid relationship
num=ah.copy()
for c in ['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']:num[c]=pd.to_numeric(num[c].replace('',np.nan),errors='coerce')
print('universe > pop', (num.poverty_universe_est>num.total_population_est).sum(),'below > universe',(num.below_poverty_est>num.poverty_universe_est).sum(),'income neg',(num.median_household_income_usd_est<0).sum())
print('missing income details',num[num.median_household_income_usd_est.isna()][['GEOID','NAME']].to_string(index=False))
