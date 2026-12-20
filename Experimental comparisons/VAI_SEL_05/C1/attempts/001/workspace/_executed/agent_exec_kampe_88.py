import pandas as pd,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p); d['date_local']=pd.to_datetime(d.date_local); x=d[(d.state_fips==48)&d.county_fips.isin([201,453])&(d.date_local.dt.year==2024)&d.sample_duration.isin(['1 HOUR','24-HR BLK AVG'])]
# collapse by site-duration-date; location/site grouping
s=x.groupby(['county_fips','site_num','sample_duration',x.date_local.dt.month.rename('month')]).agg(days=('date_local','nunique'),mean=('pm25_daily_mean','mean'))
print(s.loc[(201,s.index.get_level_values('site_num')==1035)].to_string() if False else '')
print(s.reset_index().query('site_num==1035').to_string(index=False))
for dur in ['1 HOUR','24-HR BLK AVG']:
 q=x[x.sample_duration==dur].groupby(['county_fips','site_num','date_local'],as_index=False).pm25_daily_mean.mean()
 site=q.groupby(['county_fips','site_num']).agg(mean=('pm25_daily_mean','mean'),days=('date_local','nunique'))
 print('\n',dur)
 for c in [201,453]:
  a=site.loc[c]; print(c,'all sites',a['mean'].mean(),'>=300',a[a.days>=300]['mean'].mean(),'sites',len(a[a.days>=300]),'minmax',a['mean'].min(),a['mean'].max())
 # day weighted average of month means equal monthly site weights
 q['month']=q.date_local.dt.month
 sm=q.groupby(['county_fips','site_num','month']).pm25_daily_mean.mean().groupby(['county_fips','site_num']).mean()
 for c in [201,453]: print('monthly balanced',c,sm.loc[c].mean())
