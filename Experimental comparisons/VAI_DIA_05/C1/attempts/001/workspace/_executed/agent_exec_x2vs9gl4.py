import pandas as pd, numpy as np, os
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(D/'pm25_daily.csv', low_memory=False)
d['date_local']=pd.to_datetime(d.date_local)
x=d[(d.state_fips==12)&(d.county_fips.isin([11,86]))&(d.date_local.dt.year==2024)].copy()
for dur in ['24-HR BLK AVG','1 HOUR','24 HOUR']:
 z=x[x.sample_duration==dur]
 print('\n',dur)
 for co,g in z.groupby('county_fips'):
  print(co,'n',len(g),'sites',g.site_num.nunique(),'mean',g.pm25_daily_mean.mean(),'med',g.pm25_daily_mean.median(),'max',g.pm25_daily_mean.max(),'p95',g.pm25_daily_mean.quantile(.95),'date count',g.date_local.nunique())
  s=g.groupby('site_num').pm25_daily_mean.agg(['count','mean','median','max'])
  print(s.to_string())
  sd=g.groupby(['site_num','date_local']).pm25_daily_mean.mean()
  print('site-day balanced',sd.mean(),'site equal',sd.groupby(level=0).mean().mean(),'day mean avg',g.groupby('date_local').pm25_daily_mean.mean().mean())
# Site day paired 24-HR block
z=x[x.sample_duration=='24-HR BLK AVG']
sd=z.groupby(['county_fips','site_num','date_local']).pm25_daily_mean.mean().reset_index()
daily=sd.groupby(['county_fips','date_local']).pm25_daily_mean.mean().unstack(0)
print('\npaired county-date all common', daily.dropna().shape, daily.dropna().mean(), (daily[11]-daily[86]).dropna().mean(), (daily[11]-daily[86]).dropna().median())
# paired all dates both have data, and site coverage count
print('date coverage count',sd.groupby('county_fips').date_local.nunique())
