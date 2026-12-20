import os,pandas as pd,numpy as np
D=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'))
D=D[(D.state_fips==42)&D.date_local.str[:4].isin(['2023','2024'])].copy(); D['date']=pd.to_datetime(D.date_local); D['year']=D.date.dt.year
pols={'strict_24h_like':['24-HR BLK AVG','24 HOUR'],'24hr_block_average_only':['24-HR BLK AVG'],'1hr_daily_mean_only':['1 HOUR'],'24hour_duration_only':['24 HOUR']}
for pol,durs in pols.items():
 x=D[D.sample_duration.isin(durs)]
 b=x.groupby(['county_fips','site_num','date','year','sample_duration'],as_index=False).pm25_daily_mean.mean()
 day=b.groupby(['county_fips','site_num','date','year'],as_index=False).pm25_daily_mean.mean()
 sy=day.groupby(['county_fips','site_num','year']).agg(mean=('pm25_daily_mean','mean'),days=('date','nunique'),months=('date',lambda z:z.dt.month.nunique())).reset_index()
 print('\n',pol)
 for label,mask in [('all',pd.Series(True,index=sy.index)),('30d9m',(sy.days>=30)&(sy.months>=9)),('60d11m',(sy.days>=60)&(sy.months>=11))]:
  q=sy[mask].pivot(index=['county_fips','site_num'],columns='year',values='mean')
  pair=q.dropna(subset=[2023,2024]);
  print(label,'siteyrs',sy[mask].groupby('year').size().to_dict(),'paired',len(pair),'diff',round((pair[2024]-pair[2023]).mean(),3) if len(pair) else None,'means',pair[[2023,2024]].mean().round(3).to_dict())
# raw row means
print('\nraw means')
print(D.groupby(['year','sample_duration']).pm25_daily_mean.agg(['size','mean']).round(3).to_string())
# pair hourly blk diffs yearly
q=D[D.sample_duration.isin(['1 HOUR','24-HR BLK AVG'])].pivot_table(index=['county_fips','site_num','poc','date_local'],columns='sample_duration',values='pm25_daily_mean',aggfunc='mean').dropna()
print('pair',len(q),'mean abs diff', (q['1 HOUR']-q['24-HR BLK AVG']).abs().mean(),'p95 abs', (q['1 HOUR']-q['24-HR BLK AVG']).abs().quantile(.95),'max', (q['1 HOUR']-q['24-HR BLK AVG']).abs().max())
print('pair by year',(q.assign(y=q.index.get_level_values('date_local').str[:4]).groupby('y').apply(lambda z:pd.Series({'n':len(z),'mean_diff_hour_minus_blk':(z['1 HOUR']-z['24-HR BLK AVG']).mean()})).to_string()))
