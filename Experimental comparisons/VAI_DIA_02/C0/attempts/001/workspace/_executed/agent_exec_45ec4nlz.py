import pandas as pd, numpy as np, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p); d['date']=pd.to_datetime(d.date_local); d['year']=d.date.dt.year; pa=d[d.state_fips==42].copy(); key=['county_fips','site_num','poc','date']; b=pa.sample_duration.eq('24-HR BLK AVG').groupby([pa[c] for c in key]).transform('any'); cl=pa[~(pa.sample_duration.eq('1 HOUR')&b)].copy(); sd=cl.groupby(['county_fips','site_num','year','date'],as_index=False).pm25_daily_mean.mean().rename(columns={'pm25_daily_mean':'v'}); sy=sd.groupby(['county_fips','site_num','year']).v.mean().unstack();
print('raw records',len(pa),pa.groupby('year').size().to_dict())
print('rows excluded for duplicate',len(pa)-len(cl),pa.loc[pa.sample_duration.eq('1 HOUR') & b].groupby('year').size().to_dict())
print('PA sites counties',pa[['county_fips','site_num']].drop_duplicates().shape[0], pa.county_fips.nunique(), 'POCs',pa.poc.nunique())
print('raw pooled means',pa.groupby('year').pm25_daily_mean.mean().to_dict())
print('site day means',sd.groupby('year').v.mean().to_dict())
print('equal site means',sy.mean().to_dict(), 'change',sy[2024].mean()-sy[2023].mean(), 'pct',100*(sy[2024].mean()/sy[2023].mean()-1))
print('overall site-day pct',100*(sd[sd.year.eq(2024)].v.mean()/sd[sd.year.eq(2023)].v.mean()-1))
print('exclude date',100*(9.756505634042806/7.133443923853924-1), 'equal-site excluding',100*(7.079889298383537/9.417710166013498-1))
print('record pct change', (40693/51112-1)*100, 'unique sites-days change',(17160/15377-1)*100)
print('duration count',pd.crosstab(pa.year,pa.sample_duration).to_dict())
print('duplicate daily groups by year',pa[pa.sample_duration.eq('1 HOUR') & b].groupby('year').size().to_dict())
print('no missing',pa.isna().sum().sum(),'range',pa.pm25_daily_mean.min(),pa.pm25_daily_mean.max(),'zero',sum(pa.pm25_daily_mean==0),'negative',sum(pa.pm25_daily_mean<0))