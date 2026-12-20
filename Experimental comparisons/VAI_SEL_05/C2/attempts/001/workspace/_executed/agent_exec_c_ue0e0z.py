import pandas as pd,os
x=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'),parse_dates=['date_local']);x=x[(x.state_fips==48)&x.county_fips.isin([201,453])&(x.date_local.dt.year==2024)&(x.sample_duration=='24-HR BLK AVG')]
s=x.groupby(['county_fips','site_num']).pm25_daily_mean.agg(['mean','count']); print(s.to_string())
# county equal site by day paired difference distribution
x=x.groupby(['county_fips','site_num','date_local']).pm25_daily_mean.mean().reset_index(); cov=x.groupby(['county_fips','site_num']).date_local.nunique(); good={c:list(cov[cov.index.get_level_values(0)==c][cov[cov.index.get_level_values(0)==c]>=275].index.get_level_values(1)) for c in [201,453]}
x=x[x.apply(lambda r:r.site_num in good[r.county_fips],axis=1)]
d=x.groupby(['county_fips','date_local']).pm25_daily_mean.mean().reset_index().pivot(index='date_local',columns='county_fips',values='pm25_daily_mean').dropna(); z=d[201]-d[453]
print('diff positive fraction', (z>0).mean(), 'median', z.median(), 'q10 q90',z.quantile([.1,.9]).to_dict())