import os, pandas as pd, numpy as np
from pathlib import Path
out=Path(os.environ['AGENT_WORKSPACE']); raw=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'); pa=raw[raw.state_fips.eq(42)].copy(); pa['year']=pd.to_datetime(pa.date_local).dt.year
print('raw means',pa.groupby('year').pm25_daily_mean.mean().to_dict())
print('raw mean pct',100*(pa[pa.year.eq(2024)].pm25_daily_mean.mean()/pa[pa.year.eq(2023)].pm25_daily_mean.mean()-1))
print('single key combos',pa.groupby(['year','sample_duration']).agg(minobs=('observation_count','min'),maxobs=('observation_count','max'),pocs=('poc','nunique')).to_string())
print('duration records pocs',pa[pa.sample_duration.eq('24-HR BLK AVG')].groupby('year').poc.nunique().to_dict())
print('site-poc distinct',pa[pa.sample_duration.eq('24-HR BLK AVG')].groupby('year').apply(lambda x:x[['county_fips','site_num','poc']].drop_duplicates().shape[0]).to_dict())