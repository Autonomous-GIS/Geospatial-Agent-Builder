import os,pandas as pd,numpy as np
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
d=pd.read_csv(p,parse_dates=['date_local']); w=d[d.state_fips==53]
a=w[w.sample_duration=='1 HOUR']; b=w[w.sample_duration=='24-HR BLK AVG']
keys=['county_fips','site_num','poc','date_local']
m=a.merge(b,on=keys,suffixes=('_1h','_blk'))
print('matched rows',len(m),'value corr',m.pm25_daily_mean_1h.corr(m.pm25_daily_mean_blk),'mean diff 1h-blk', (m.pm25_daily_mean_1h-m.pm25_daily_mean_blk).mean(),'abs diff median/max', (m.pm25_daily_mean_1h-m.pm25_daily_mean_blk).abs().median(),(m.pm25_daily_mean_1h-m.pm25_daily_mean_blk).abs().max())
print(m[['date_local','county_fips','site_num','poc','pm25_daily_mean_1h','observation_count_1h','pm25_daily_mean_blk','observation_count_blk']].head(15).to_string(index=False))
print('observation count 1 hour q',a.observation_count.value_counts().sort_index().to_dict())
