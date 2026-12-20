import pandas as pd, os, numpy as np
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p,parse_dates=['date_local']); d=d[(d.state_fips==48)&d.county_fips.isin([201,453])&(d.date_local.dt.year==2024)&(d.sample_duration=='24-HR BLK AVG')]
# eligible sites
coverage=d.groupby(['county_fips','site_num']).date_local.nunique(); good={c:list(coverage.loc[c][coverage.loc[c]>=275].index) for c in [201,453]}
d=d[d.apply(lambda r:r.site_num in good[r.county_fips],axis=1)]
for date in ['2024-01-01','2024-01-02']:
 z=d[d.date_local==date]
 print(date, z.groupby('county_fips').pm25_daily_mean.agg(['mean','median','count','max']).to_dict('index'), z[['county_fips','site_num','pm25_daily_mean','observation_count']].to_dict('records'))
# annual site equally weighted, excluding Jan1 entirely; also paired daily county means
site_means=d[d.date_local!=pd.Timestamp('2024-01-01')].groupby(['county_fips','site_num']).pm25_daily_mean.mean().groupby(level=0).mean()
print('equal site excluding Jan1',site_means.to_dict(),'diff',site_means[201]-site_means[453])
sd=d.groupby(['county_fips','date_local','site_num']).pm25_daily_mean.mean().reset_index()
daily=sd.groupby(['county_fips','date_local']).pm25_daily_mean.mean().reset_index().pivot(index='date_local',columns='county_fips',values='pm25_daily_mean').dropna()
print('matched diff overall', (daily[201]-daily[453]).mean(), 'exclude Jan1', (daily.drop(index=pd.Timestamp('2024-01-01'))[201]-daily.drop(index=pd.Timestamp('2024-01-01'))[453]).mean())
print('primary annual means regular',d.groupby(['county_fips','site_num']).pm25_daily_mean.mean().groupby(level=0).mean().to_dict())
