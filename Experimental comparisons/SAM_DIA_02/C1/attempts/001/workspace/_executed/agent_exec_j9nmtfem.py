import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p,dtype=str); d=d[d.state_fips.str.zfill(2)=='42'].copy(); d['date']=pd.to_datetime(d.date_local); d['year']=d.date.dt.year
q=d[d.sample_duration.isin(['24 HOUR','24-HR BLK AVG'])]
# pocs eligible count daily
counts=q.groupby(['county_fips','site_num','poc','year']).date_local.nunique().unstack(fill_value=0).reset_index()
for y in (2023,2024):
 if y not in counts: counts[y]=0
eligible=counts[(counts[2023]>=274)&(counts[2024]>=275)][['county_fips','site_num','poc']]
qq=q.merge(eligible,on=['county_fips','site_num','poc'])
print(qq.groupby(['county_fips','site_num','poc']).sample_duration.nunique().value_counts().to_dict())
print(qq.groupby(['sample_duration','year']).size().to_string())
# calculate stable daily site estimates and paired common month/day coverage
qq['date']=pd.to_datetime(qq.date_local); qq['year']=qq.date.dt.year; qq['value']=pd.to_numeric(qq.pm25_daily_mean)
daily=qq.groupby(['county_fips','site_num','year','date']).value.mean().reset_index()
daily['md']=daily.date.dt.strftime('%m-%d')
w=daily.pivot(index=['county_fips','site_num','md'],columns='year',values='value')
paired=w.dropna(subset=[2023,2024]).reset_index()
pairn=paired.groupby(['county_fips','site_num']).size()
print('sites',pairn.size,'pair days stats',pairn.describe().to_dict(),'under274', (pairn<274).sum())
print('under pairs',pairn[pairn<274].to_string())