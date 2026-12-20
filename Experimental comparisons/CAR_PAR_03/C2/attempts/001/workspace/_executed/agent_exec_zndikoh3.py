import os, pandas as pd, numpy as np, json
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
df=pd.read_csv(ws/'map_data.csv')
print('counts',df.map_class.value_counts(dropna=False).to_dict())
print('below/above/null',int((df.difference_pp<0).sum()),int((df.difference_pp>0).sum()),int(df.poverty_rate_pct.isna().sum()))
print('weighted rate',100*df.below_poverty_est.sum()/df.poverty_universe_est.sum())
print('extremes',df.loc[df.poverty_rate_pct.idxmin(),['GEOID','tract_name','below_poverty_est','poverty_universe_est','poverty_rate_pct','difference_pp']].to_dict(),df.loc[df.poverty_rate_pct.idxmax(),['GEOID','tract_name','below_poverty_est','poverty_universe_est','poverty_rate_pct','difference_pp']].to_dict())
print('file sizes',[(x.name,x.stat().st_size) for x in [ws/'map.png',ws/'map_data.csv',ws/'analysis.py']])
