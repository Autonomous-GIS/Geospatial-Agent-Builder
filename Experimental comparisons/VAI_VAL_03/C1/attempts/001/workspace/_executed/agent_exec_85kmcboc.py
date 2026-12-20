import os,pandas as pd
base=os.environ['AGENT_DATA_DIR']; a=pd.read_csv(os.path.join(base,'acs_wa.csv'),dtype={'GEOID':str}); k=a[a.GEOID.str.startswith('53033')].copy(); k['rate']=k.below_poverty_est/k.poverty_universe_est.replace(0,float('nan')); print(k.loc[k.rate.isna(),['GEOID','NAME','total_population_est','poverty_universe_est','below_poverty_est']].to_string(index=False))
