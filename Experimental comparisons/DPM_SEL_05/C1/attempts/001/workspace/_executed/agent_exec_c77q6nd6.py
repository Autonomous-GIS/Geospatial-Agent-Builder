import pandas as pd, pathlib, os
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'; d=pd.read_csv(p,dtype={'state_fips':'string','county_fips':'string','site_num':'string','poc':'string'}); x=d[(d.state_fips=='42') & d.date_local.str.startswith('2024')].copy();
k=['state_fips','county_fips','site_num','poc','date_local']
# all unique combos duration selection priority
x['priority']=x.sample_duration.map({'24-HR BLK AVG':0,'24 HOUR':1,'1 HOUR':2}).fillna(9)
x['complete_hourly']=x.sample_duration.ne('1 HOUR') | x.observation_count.eq(24)
valid=x[x.complete_hourly].sort_values(['priority']).drop_duplicates(k,keep='first')
print('base keys',x[k].drop_duplicates().shape[0],'valid selected',len(valid),'excluded incomplete-only',x[k].drop_duplicates().shape[0]-len(valid))
print('selected duration',valid.sample_duration.value_counts().to_dict(),'obs count fallback selection',valid[valid.sample_duration=='1 HOUR'].observation_count.value_counts().to_dict())
# site day aggregate support
sd=valid.groupby(['state_fips','county_fips','site_num','date_local']).agg(channels=('poc','nunique'),obs=('pm25_daily_mean','count')).reset_index()
print('site-days',len(sd),'sites',sd[['state_fips','county_fips','site_num']].drop_duplicates().shape[0], 'multiple channel site-days',int((sd.channels>1).sum()))
print('county support')
print(sd.groupby('county_fips').agg(site_days=('date_local','size'),sites=('site_num','nunique'),days=('date_local','nunique')).to_string())
print('1h no-alternate count',len(x[(x.sample_duration=='1 HOUR') & ~x.duplicated(k,keep=False)]))
