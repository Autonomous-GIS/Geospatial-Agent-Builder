import os,pathlib,pandas as pd,numpy as np
p=pathlib.Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(p/'acs_pa.csv'); c=d[(d.state==42)&(d.county==27)].copy(); c['rate']=c.below_poverty_est/c.poverty_universe_est
print(c[c.poverty_universe_est==0][['GEOID','NAME','total_population_est','poverty_universe_est','below_poverty_est','rate']].to_string(index=False))
print(c[c.rate.replace([np.inf,-np.inf],np.nan).isna()][['GEOID','NAME']].to_string(index=False))
