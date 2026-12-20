import os,pandas as pd
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); d=pd.read_csv(W/'income_ranking.csv',dtype={'GEOID':str})
print(d.shape,d.columns.tolist(),'ranked',d['rank'].notna().sum(),'missing income',d['median_household_income_usd_est'].isna().sum(),'ordered',d['median_household_income_usd_est'].dropna().is_monotonic_decreasing,'unique GEOID',d.GEOID.nunique(),'all null rank income missing',d.loc[d['rank'].isna(),'median_household_income_usd_est'].isna().all())
print(d.head(2).to_string(index=False)); print(d.tail(2).to_string(index=False))