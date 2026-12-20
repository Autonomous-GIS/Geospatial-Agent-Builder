import pandas as pd,os
from pathlib import Path
a=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'acs_wa.csv',dtype={'GEOID':str})
k=a[a.GEOID.str.startswith('53033')]
print(len(k)); print(k[k.poverty_universe_est<=0][['GEOID','NAME','total_population_est','poverty_universe_est','below_poverty_est']].to_string(index=False)); print(k[['total_population_est','poverty_universe_est','below_poverty_est']].describe().to_string())