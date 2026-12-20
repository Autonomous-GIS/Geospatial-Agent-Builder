import os,pandas as pd
x=pd.read_csv(os.environ['AGENT_WORKSPACE']+'/travis_health_geography.csv');
for t in (5,10,20):
 bad=x[f'within_{t}_miles'] != (x.distance_to_nearest_open_acute_miles<=t); print(t,bad.sum()); print(x.loc[bad,['GEOID','distance_to_nearest_open_acute_miles',f'within_{t}_miles']].to_string(index=False))