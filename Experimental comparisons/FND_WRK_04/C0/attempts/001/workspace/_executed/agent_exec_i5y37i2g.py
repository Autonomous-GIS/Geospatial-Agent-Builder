import pandas as pd, numpy as np, os
D=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'),parse_dates=['date_local'])
q=D[D.sample_duration.isin(['24 HOUR','24-HR BLK AVG']) & D.state_fips.isin([42,53])].copy(); q['year']=q.date_local.dt.year
# site-date average across POCs/durations
sd=q.groupby(['state_fips','county_fips','site_num','date_local','year'],as_index=False).pm25_daily_mean.mean()
sy=sd.groupby(['state_fips','county_fips','site_num','year']).agg(mean=('pm25_daily_mean','mean'),days=('pm25_daily_mean','size'),months=('date_local',lambda x:x.dt.month.nunique())).reset_index()
print('site-year ranges:')
print(sy.groupby(['state_fips','year']).agg(sites=('site_num','size'), daymed=('days','median'), daymin=('days','min'), dayq10=('days',lambda x:x.quantile(.1)), monthsmin=('months','min')).to_string())
print('site summaries')
for st in [42,53]:
 print('ST',st)
 a=sy[sy.state_fips==st].pivot(index=['county_fips','site_num'],columns='year',values='mean')
 print('all sites years',a.notna().sum().to_dict(),'matched',a.dropna().shape[0], 'mean diff', (a[2024]-a[2023]).mean(),'annual means',a.mean().to_dict())
 print('med site change', (a[2024]-a[2023]).median())
