import pandas as pd,os
acs=pd.read_csv(os.environ['AGENT_DATA_DIR']+'/acs_wa.csv',dtype={'GEOID':str})
k=acs[acs.GEOID.str.startswith('53033')]
print(k[k.poverty_universe_est<=0][['GEOID','NAME','poverty_universe_est','below_poverty_est','total_population_est']].to_string(index=False))