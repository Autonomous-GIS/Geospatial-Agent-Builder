import pandas as pd,os
x=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'acs_wa.csv'),dtype={'GEOID':str}); k=x[x.GEOID.str.startswith('53033')]
print(k[['GEOID','poverty_universe_est','below_poverty_est']].describe().to_string());print(k[k.poverty_universe_est<=0][['GEOID','NAME','poverty_universe_est','below_poverty_est']].to_string(index=False)); print(k.isna().sum().to_dict())