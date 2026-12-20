import pandas as pd, numpy as np, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p); d['date']=pd.to_datetime(d.date_local); d['year']=d.date.dt.year; pa=d[d.state_fips.eq(42)].copy(); key=['county_fips','site_num','poc','date']; has_blk=pa.sample_duration.eq('24-HR BLK AVG').groupby([pa[c] for c in key]).transform('any'); clean=pa[~(pa.sample_duration.eq('1 HOUR') & has_blk)].copy()
sd=clean.groupby(['county_fips','site_num','year','date']).agg(value=('pm25_daily_mean','mean'), n_poc=('poc','nunique'), n_records=('pm25_daily_mean','size')).reset_index()
sites=sd.groupby(['county_fips','site_num','year']).agg(site_mean=('value','mean'),days=('date','nunique'), mean_pocs=('n_poc','mean')).reset_index()
for y in [2023,2024]:
 print(y,'state day mean',sd[sd.year==y].value.mean(),'equal site mean',sites[sites.year==y].site_mean.mean(),'site days',len(sd[sd.year==y]),'sites',len(sites[sites.year==y]),'mean days/site',sites[sites.year==y].days.mean(),'min days',sites[sites.year==y].days.min(),'max days',sites[sites.year==y].days.max())
print('delta',sites.pivot(index=['county_fips','site_num'],columns='year',values='site_mean').eval('`2024` - `2023`').describe().to_dict())
sd2=sd[~((sd.year==2023)&(sd.date==pd.Timestamp('2023-06-07')))]
print('june7 station-day',sd[(sd.year==2023)&(sd.date==pd.Timestamp('2023-06-07'))].value.agg(['count','mean','median','max']).to_dict())
print('mean excluding june7',sd2.groupby('year').value.mean().to_dict())
ss2=sd2.groupby(['county_fips','site_num','year']).value.mean().reset_index()
print('equal station excluding date',ss2.groupby('year').value.mean().to_dict())
print('top daily state site avg')
print(sd.groupby(['year','date']).value.mean().groupby('year').nlargest(4).to_string())
# monthly summary
print('monthly mean canonical site-day')
print(sd.assign(month=sd.date.dt.month).groupby(['year','month']).value.mean().round(2).to_string())