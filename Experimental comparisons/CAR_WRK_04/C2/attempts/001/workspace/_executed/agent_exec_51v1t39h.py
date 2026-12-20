import os, pandas as pd
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
d=pd.read_csv(w/'map_data.csv')
print(d.loc[d.poverty_universe_est.eq(0),['GEOID','NAMELSAD','poverty_universe_est','below_poverty_est','poverty_rate_pct']].to_dict('records'))
print(d.loc[d.poverty_rate_pct.eq(100),['GEOID','NAMELSAD','poverty_universe_est','below_poverty_est','poverty_rate_pct']].to_dict('records'))
