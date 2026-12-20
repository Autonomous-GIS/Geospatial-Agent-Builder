import os,pandas as pd,numpy as np
p=os.path.join(os.environ['AGENT_WORKSPACE'],'centre_poverty_estimates.csv'); d=pd.read_csv(p,dtype={'GEOID':str})
print('shape',d.shape,'types',d.dtypes.to_dict())
print('summary',d.iloc[0][['GEOID','total_population_est','poverty_universe_est','below_poverty_est','total_pop_denominator_rate_pct','poverty_universe_rate_pct']].to_dict())
print('blank poverty rate tract rows',d[d.geography_type=='Census tract'].poverty_universe_rate_pct.isna().sum())
print('tract count',sum(d.geography_type=='Census tract'))
print('conservation',d.iloc[0].total_population_est==d.iloc[1:].total_population_est.sum(),d.iloc[0].poverty_universe_est==d.iloc[1:].poverty_universe_est.sum(),d.iloc[0].below_poverty_est==d.iloc[1:].below_poverty_est.sum())