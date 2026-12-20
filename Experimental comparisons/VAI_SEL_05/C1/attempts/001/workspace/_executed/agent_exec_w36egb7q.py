import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(p)
df['date_local']=pd.to_datetime(df.date_local)
x=df[(df.state_fips==48)&(df.county_fips.isin([201,453]))&(df.date_local.dt.year==2024)].copy()
print('all rows',len(df),'selected',len(x))
for c in ['county_fips','site_num','poc','sample_duration','units']:
 print('\n',c, x.groupby(c,dropna=False).size().to_dict())
print('\ncounty rows/day range',x.groupby('county_fips').agg(rows=('pm25_daily_mean','size'),dates=('date_local','nunique'),sites=('site_num','nunique'),mean=('pm25_daily_mean','mean'),median=('pm25_daily_mean','median'),sd=('pm25_daily_mean','std'),min=('date_local','min'),max=('date_local','max')).to_string())
print('\nsite details')
print(x.groupby(['county_fips','site_num','latitude','longitude']).agg(rows=('pm25_daily_mean','size'),pocs=('poc','nunique'),dates=('date_local','nunique'),first=('date_local','min'),last=('date_local','max'),mean=('pm25_daily_mean','mean'),median=('pm25_daily_mean','median'),obs=('observation_count','sum')).to_string())
print('\nsite-date duplicate rows',x.duplicated(['county_fips','site_num','date_local'],keep=False).sum())
print(x[x.duplicated(['county_fips','site_num','date_local'],keep=False)].sort_values(['county_fips','site_num','date_local']).head(30).to_string(index=False))