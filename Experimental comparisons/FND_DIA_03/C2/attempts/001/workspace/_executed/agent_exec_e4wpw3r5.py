import pandas as pd, numpy as np, os, json
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
df=pd.read_csv(p/'acs_fl.csv',dtype={'state':str,'county':str,'tract':str,'GEOID':str})
md=df[(df.state=='12')&(df.county=='086')].copy()
for c in ['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']:
 md[c]=pd.to_numeric(md[c],errors='coerce')
mi=md.median_household_income_usd_est.dropna()
print('tracts',len(md),'unique GEOIDs',md.GEOID.nunique(),'inc missing',md.median_household_income_usd_est.isna().sum(),'income valid',len(mi),'minmax',mi.min(),mi.max())
print('valid sums',md[['total_population_est','poverty_universe_est','below_poverty_est']].sum().to_dict())
print('complete component rows',md[['poverty_universe_est','below_poverty_est']].notna().all(axis=1).sum())
print('poverty rate',md.below_poverty_est.sum()/md.poverty_universe_est.sum())
print('unweighted mean/median',mi.mean(),mi.median())
for wt in ['total_population_est','poverty_universe_est']:
 z=md[['median_household_income_usd_est',wt]].dropna()
 print(wt,'rows',len(z),'sumw',z[wt].sum(),'weighted mean',(z.median_household_income_usd_est*z[wt]).sum()/z[wt].sum())
print('income null tract IDs',md.loc[md.median_household_income_usd_est.isna(),'GEOID'].tolist())
print('nonpositive counts', {c:int((md[c]<=0).sum()) for c in ['total_population_est','poverty_universe_est']})
print('below exceeds universe',int((md.below_poverty_est>md.poverty_universe_est).sum()))
print('csv dtypes errors?')
