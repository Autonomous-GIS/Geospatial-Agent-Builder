import pandas as pd,numpy as np,os
D=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'),parse_dates=['date_local'])
q=D[(D.state_fips.isin([42,53]))&D.sample_duration.isin(['24 HOUR','24-HR BLK AVG'])].copy(); q['year']=q.date_local.dt.year
# flags and coverage
sd=q.groupby(['state_fips','county_fips','site_num','date_local','year'],as_index=False).pm25_daily_mean.mean()
sy=sd.groupby(['state_fips','county_fips','site_num','year']).agg(mean=('pm25_daily_mean','mean'),days=('pm25_daily_mean','size'),months=('date_local',lambda x:x.dt.month.nunique())).reset_index()
piv=sy.pivot(index=['state_fips','county_fips','site_num'],columns='year',values=['mean','days','months'])
for st in [42,53]:
 sub=piv.loc[st]
 both=sub['mean'].dropna().index
 print('state',st,'matched',len(both))
 for min_days in [60,120,180,250]:
  ids=sub.index[(sub['mean'][2023]>=0)&(sub['mean'][2024]>=0)&(sub['days'][2023]>=min_days)&(sub['days'][2024]>=min_days)]
  vals=sub.loc[ids,('mean',2024)]-sub.loc[ids,('mean',2023)]
  print(min_days,len(ids),vals.mean())
 for min_month in [9,10,12]:
  ids=sub.index[(sub['months'][2023]>=min_month)&(sub['months'][2024]>=min_month)]
  print('month',min_month,len(ids),(sub.loc[ids,('mean',2024)]-sub.loc[ids,('mean',2023)]).mean())
# duration-specific annual station means and match compare
for dur in ['24 HOUR','24-HR BLK AVG']:
 x=D[(D.state_fips.isin([42,53]))&(D.sample_duration==dur)].copy(); x['year']=x.date_local.dt.year
 sm=x.groupby(['state_fips','county_fips','site_num','date_local','year'],as_index=False).pm25_daily_mean.mean()
 yy=sm.groupby(['state_fips','county_fips','site_num','year']).pm25_daily_mean.mean().unstack('year')
 print('\n',dur)
 for st in [42,53]:
  z=yy.loc[st].dropna(); print(st,len(z),z.mean().to_dict(), 'matcheddelta', (z[2024]-z[2023]).mean())
