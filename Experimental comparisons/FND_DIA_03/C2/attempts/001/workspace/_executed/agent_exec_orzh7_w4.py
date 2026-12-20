import pandas as pd, os
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
x=pd.read_csv(w/'aggregation_comparison.csv')
print('csv IDs',x.alternative.is_unique,'rows',len(x),'median value blank',pd.isna(x.loc[x.alternative.eq('Direct county median household income'),'value']).all())
raw=pd.read_csv(d/'acs_fl.csv',dtype={'state':str,'county':str,'GEOID':str})
m=raw[(raw.state=='12')&(raw.county=='086')].copy()
for k in ['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']:
 m[k]=pd.to_numeric(m[k],errors='coerce')
y=m[m.median_household_income_usd_est.notna()]
print('county rows/IDs/income missing',len(m),m.GEOID.nunique(),m.median_household_income_usd_est.isna().sum())
print('summaries',round(y.median_household_income_usd_est.median(),2),round(y.median_household_income_usd_est.mean(),2),round((y.median_household_income_usd_est*y.total_population_est).sum()/y.total_population_est.sum(),2),round((y.median_household_income_usd_est*y.poverty_universe_est).sum()/y.poverty_universe_est.sum(),2))
print('totals/rate',int(m.total_population_est.sum()),int(m.below_poverty_est.sum()),int(m.poverty_universe_est.sum()),round(m.below_poverty_est.sum()/m.poverty_universe_est.sum()*100,4))
print('income range',m.median_household_income_usd_est.min(),m.median_household_income_usd_est.max(),'rows with valid components',m[['below_poverty_est','poverty_universe_est']].notna().all(axis=1).sum())
