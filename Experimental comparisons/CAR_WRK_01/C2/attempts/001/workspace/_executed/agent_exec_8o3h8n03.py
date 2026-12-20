import os,pandas as pd
p=os.path.join(os.environ['AGENT_WORKSPACE'],'mapped_values.csv'); v=pd.read_csv(p,dtype={'GEOID':str})
print(v[v.GEOID=='42027012100'][['GEOID','tract_name','poverty_universe_est','below_poverty_est','poverty_rate_pct']].to_string(index=False))
print(v[v.poverty_universe_est==0][['GEOID','tract_name','poverty_rate_pct']].to_string(index=False))