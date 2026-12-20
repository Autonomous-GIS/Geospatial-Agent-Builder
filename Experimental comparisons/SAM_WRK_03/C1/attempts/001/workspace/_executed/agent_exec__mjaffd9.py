import pandas as pd,os
x=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'acs_pa.csv')); c=x[(x.state==42)&(x.county==27)]
print(c[(c.poverty_universe_est<=0)|(c[['total_population_est','poverty_universe_est','below_poverty_est']]<0).any(axis=1)][['NAME','GEOID','total_population_est','poverty_universe_est','below_poverty_est']].to_string(index=False))
print(c[['total_population_est','poverty_universe_est','below_poverty_est']].describe())