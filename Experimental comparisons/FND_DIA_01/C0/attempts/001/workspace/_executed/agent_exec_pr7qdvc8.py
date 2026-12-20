import os,pandas as pd
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); p=W/'income_ranking.csv'
d=pd.read_csv(p,dtype={'GEOID':str})
print(d.shape,d.columns.tolist(), 'rank nonnull',d['rank'].notna().sum(),'income missing',d['median_household_income_usd_est'].isna().sum(),'ordered',d['median_household_income_usd_est'].dropna().is_monotonic_decreasing,'unique geoid',d.GEOID.nunique(),'null rank missing matches',d.loc[d.rank.isna(),'median_household_income_usd_est'].isna().all())
print(d.head(2).to_string(index=False)); print(d.tail(2).to_string(index=False))