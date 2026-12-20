import os,pandas as pd
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
r=pd.read_csv(ws/'results.csv',dtype={'GEOID':'string'}); s=pd.read_csv(base/'acs_wa.csv',dtype='string'); k=s[(s.state=='53')&(s.county=='033')].set_index('GEOID')
for c in ['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']:
 x=pd.to_numeric(r[c],errors='coerce').reset_index(drop=True)
 y=pd.to_numeric(k.loc[r.GEOID,c],errors='coerce').reset_index(drop=True)
 m=~(x.eq(y)|(x.isna()&y.isna()))
 print(c,'mismatches',int(m.sum()), [(r.loc[i,'GEOID'],x[i],y[i]) for i in list(m[m].index[:5])])
