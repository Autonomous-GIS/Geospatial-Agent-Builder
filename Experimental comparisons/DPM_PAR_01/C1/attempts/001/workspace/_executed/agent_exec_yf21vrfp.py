import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p)
print('states', d.state_fips.value_counts().head(15).to_dict())
pa=d[(d.state_fips==42)&(d.date_local.str[:4].isin(['2023','2024']))].copy()
print('PA rows',len(pa),'sites',pa.groupby(['county_fips','site_num']).ngroups,'POCs',pa.poc.nunique())
for c in ['units','sample_duration']:
 print(c,pa[c].value_counts().to_dict())
print('dates',pa.date_local.min(),pa.date_local.max(),'years',pa.date_local.str[:4].value_counts().to_dict())
print('value',pa.pm25_daily_mean.describe(percentiles=[.01,.05,.5,.95,.99]).to_dict())
print('obs count',pa.observation_count.describe().to_dict(),pa.observation_count.value_counts().head(20).to_dict())
# keys duplicate rows and station-day
key=['state_fips','county_fips','site_num','poc','date_local']
print('exact key duplicates', pa.duplicated(key).sum())
print('station-date with >1 POC', (pa.groupby(['county_fips','site_num','date_local']).size()>1).sum())
print('POC coverage per site',pa.groupby(['county_fips','site_num']).poc.nunique().value_counts().to_dict())
print('site names num records')
print(pa.groupby(['county_fips','site_num']).agg(n=('date_local','size'),pocs=('poc','nunique'),lat=('latitude','first'),lon=('longitude','first')).sort_values('n',ascending=False).head(20).to_string())