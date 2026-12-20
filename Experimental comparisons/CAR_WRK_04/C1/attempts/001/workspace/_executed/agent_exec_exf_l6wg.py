import os,pandas as pd
W=os.environ['AGENT_WORKSPACE']; d=pd.read_csv(os.path.join(W,'map_data.csv'))
print(d[['GEOID','acs_tract_name','poverty_universe_est','below_poverty_est','poverty_rate_pct','area_in_5km_neighborhoods_pct']].to_string(index=False))
