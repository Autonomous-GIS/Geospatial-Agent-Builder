import os,pandas as pd,numpy as np
mi=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'acs_fl.csv'),dtype={'state':str,'county':str})
mi=mi[(mi.state=='12')&(mi.county=='086')].dropna(subset=['median_household_income_usd_est'])
def wmedian(vals,weights):
 o=np.argsort(vals); v=np.asarray(vals)[o]; w=np.asarray(weights)[o]; return v[np.searchsorted(np.cumsum(w),w.sum()/2,side='left')]
print(wmedian(mi.median_household_income_usd_est,mi.total_population_est),wmedian(mi.median_household_income_usd_est,mi.poverty_universe_est))