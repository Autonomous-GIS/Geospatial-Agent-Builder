import os,pandas as pd,numpy as np
from pathlib import Path
src=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv')
a=src.loc[src.state_fips.eq(42)&pd.to_datetime(src.date_local).dt.year.eq(2024)].copy()
a['site_id']=a.county_fips.astype(str).str.zfill(3)+'-'+a.site_num.astype(str).str.zfill(4)
# Independent reconstruction of the specified daily key/priority rule.
a['rank']=a.sample_duration.map({'1 HOUR':0,'24 HOUR':1,'24-HR BLK AVG':2}).fillna(3)
a=a.sort_values('rank').drop_duplicates(['site_id','poc','date_local'])
daily=a.groupby(['site_id','date_local']).pm25_daily_mean.mean().groupby('site_id').mean()
out=pd.read_csv(Path(os.environ['AGENT_WORKSPACE'])/'map_data.csv').set_index('site_id')
delta=(daily-out.daily_mean_pm25).abs()
print('independent means match',len(daily)==len(out), 'max absolute difference',delta.max(), 'all<1e-6',bool((delta<1e-6).all()))