import pandas as pd, numpy as np, os
x=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')); x['date_local']=pd.to_datetime(x.date_local); x=x[(x.date_local.dt.year==2024)&(x.state_fips==48)&x.county_fips.isin([201,453])]
for dur,g0 in x.groupby('sample_duration'):
 print('\nDUR',dur)
 for c,g in g0.groupby('county_fips'):
  s=g.groupby('site_num').pm25_daily_mean.mean(); print(c,len(g),len(s),'record',g.pm25_daily_mean.mean(),'siteeq',s.mean(),'n shared dates',g.date_local.nunique())
 sd=g.groupby(['county_fips','date_local','site_num']).pm25_daily_mean.mean().reset_index()
 daily=sd.groupby(['county_fips','date_local']).pm25_daily_mean.mean().reset_index().pivot(index='date_local',columns='county_fips',values='pm25_daily_mean')
 shared=daily.dropna()
 print('daily county means all-date',daily.mean().to_dict(),'shared days',len(shared),'shared avg',shared.mean().to_dict(),'delta avg', (shared[201]-shared[453]).mean(),'delta median',(shared[201]-shared[453]).median())
p=x[x.sample_duration=='24-HR BLK AVG']
print('\nprimary')
for c,g in p.groupby('county_fips'):
 site=g.groupby('site_num').agg(n=('pm25_daily_mean','size'),mean=('pm25_daily_mean','mean'),first=('date_local','min'),last=('date_local','max'),lat=('latitude','first'),lon=('longitude','first'))
 print(c,site.to_string())