import pandas as pd, numpy as np, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p); d['date']=pd.to_datetime(d.date_local); d['year']=d.date.dt.year; pa=d[d.state_fips.eq(42)].copy()
# canonical: drop 1H if paired same county/site/poc/date with block avg
key=['county_fips','site_num','poc','date']
has_blk=pa.sample_duration.eq('24-HR BLK AVG').groupby([pa[c] for c in key]).transform('any')
clean=pa[~(pa.sample_duration.eq('1 HOUR') & has_blk)].copy()
print('clean rows',clean.year.value_counts().sort_index().to_dict())
print('raw stats',pa.groupby('year').pm25_daily_mean.mean().to_dict())
print('unique-key means canonical',clean.groupby('year').pm25_daily_mean.mean().to_dict())
# station-date average POCs / canonical readings. annual average station day; station-equal mean.
sd=clean.groupby(['county_fips','site_num','year','date']).agg(value=('pm25_daily_mean','mean'), n_poc=('poc','nunique'), n_records=('pm25_daily_mean','size')).reset_index()
print('station-day counts',sd.groupby('year').agg(n=('value','size'),mean=('value','mean'),median=('value','median')).to_dict('index'))
sites=sd.groupby(['county_fips','site_num','year']).agg(mean=('value','mean'),days=('date','nunique'), pocs_mean=('n_poc','mean')).reset_index()
print('equal-site yearly means',sites.groupby('year').mean(numeric_only=True).to_dict('index'))
wide=sites.pivot(index=['county_fips','site_num'],columns='year',values='mean'); print('paired site mean',wide.dropna().agg(['mean','median','std']).to_string()); delta=wide[2024]-wide[2023]; print('site delta min median max',delta.min(),delta.median(),delta.max(),'n down/up',int((delta<0).sum()),int((delta>0).sum()))
print('site stats sample')
# overall all site-day equal weight
for y in [2023,2024]:
 q=sd[sd.year==y]
 print(y,'state site-day mean',q.value.mean(),'site equal',sites[sites.year==y].mean.mean())
print('june7',sd[sd.date==pd.Timestamp('2023-06-07')].agg({'value':['count','mean','median','max']}))
print('june7 site no june7 weighted sites')
sd2=sd[sd.date != pd.Timestamp('2023-06-07')]
print(sd2.groupby('year').value.mean().to_dict())
# Site equal after omit June7
ss2=sd2.groupby(['county_fips','site_num','year']).value.mean().reset_index()
print('site equal no jun7',ss2.groupby('year').value.mean().to_dict())
print('Jun 7 rows record count, site count, peak levels',pa[pa.date.eq('2023-06-07')].shape[0],pa[pa.date.eq('2023-06-07')][['county_fips','site_num']].drop_duplicates().shape[0],pa[pa.date.eq('2023-06-07')].pm25_daily_mean.max())
# min max dates day-level state avg
print(sd.groupby(['year','date']).value.mean().sort_values(ascending=False).groupby(level=0).head(5).to_string())