import os
import pandas as pd
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'acs_wa.csv'; d=pd.read_csv(p,dtype='string',keep_default_na=False)
for c in d.columns:
 print(c, 'distinct head',d[c].drop_duplicates().head(12).tolist())
print('income missing strings',d.loc[pd.to_numeric(d.median_household_income_usd_est,errors='coerce').isna(),['NAME','GEOID','median_household_income_usd_est']].to_string(index=False))
print('population vs poverty check', ((pd.to_numeric(d.below_poverty_est)>pd.to_numeric(d.poverty_universe_est))).sum(), 'below>universe')
