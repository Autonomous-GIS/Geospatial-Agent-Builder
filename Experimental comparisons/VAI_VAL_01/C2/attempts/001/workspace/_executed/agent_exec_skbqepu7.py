import os,pandas as pd
from pathlib import Path
p=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv',parse_dates=['date_local']); z=p[(p.state_fips==12)&(p.site_num==2002)]
print(z.groupby(['county_fips','date_local'].__class__.__name__ if False else 'sample_duration').agg(rows=('site_num','size'),first=('date_local','min'),last=('date_local','max')).to_string())
print(z[['county_fips','sample_duration','date_local','pm25_daily_mean','poc']].head(8).to_string(index=False))
