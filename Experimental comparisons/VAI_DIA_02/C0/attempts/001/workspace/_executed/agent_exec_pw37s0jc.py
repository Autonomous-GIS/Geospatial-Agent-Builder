import pandas as pd,numpy as np,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p); d['date']=pd.to_datetime(d.date_local);d['year']=d.date.dt.year; pa=d[d.state_fips.eq(42)].copy(); key=['county_fips','site_num','poc','date']; blk=pa.sample_duration.eq('24-HR BLK AVG').groupby([pa[c] for c in key]).transform('any'); cl=pa[~(pa.sample_duration.eq('1 HOUR')&blk)].copy()
sd=cl.groupby(['county_fips','site_num','year','date']).pm25_daily_mean.mean().rename('value').reset_index()
site=sd.groupby(['county_fips','site_num','year']).agg(site_mean=('value','mean'),days=('date','nunique')).reset_index(); w=site.pivot(index=['county_fips','site_num'],columns='year',values='site_mean'); dif=w[2024]-w[2023]
print('delta distribution',dif.describe().round(3).to_dict(),'decreased',int((dif<0).sum()))
for y in (2023,2024):
 print('year',y,'n rows raw',len(pa[pa.year==y]),'uniq canonical',len(cl[cl.year==y]),'unique site-days',len(sd[sd.year==y]),'records raw mean',pa[pa.year==y].pm25_daily_mean.mean(),'canonical mean',cl[cl.year==y].pm25_daily_mean.mean(),'site-day mean',sd[sd.year==y].value.mean(),'site equal',site[site.year==y].site_mean.mean(),'p50 site-day',sd[sd.year==y].value.median())
no=sd[~((sd.year==2023)&(sd.date==pd.Timestamp('2023-06-07')))]
ss=no.groupby(['county_fips','site_num','year']).value.mean().reset_index()
print('exclude 2023-06-07 site day mean',no.groupby('year').value.mean().to_dict(),'station equal',ss.groupby('year').value.mean().to_dict())
print('june7',sd[(sd.year==2023)&(sd.date==pd.Timestamp('2023-06-07'))].value.agg(['count','mean','median','min','max']).to_dict())
# monthly average
print(sd.assign(month=sd.date.dt.month).groupby(['year','month']).value.mean().unstack(0).round(2).to_string())
# key unique by duration among years
print(pd.crosstab(pa.year,pa.sample_duration).to_string())
# For record count observations per sites etc
