import pandas as pd, numpy as np, pathlib, os
p=pathlib.Path(os.environ['AGENT_DATA_DIR']); df=pd.read_csv(p/'pm25_daily.csv')
df['date']=pd.to_datetime(df.date_local)
print('shape',df.shape,'dates',df.date.min(),df.date.max(),'units',df.units.value_counts().to_dict(),'duration',df.sample_duration.value_counts().to_dict())
print('states',df.state_fips.nunique(),'state 42/53',df[df.state_fips.isin([42,53])].groupby('state_fips').agg(rows=('pm25_daily_mean','size'),stations=('site_num','nunique'),pocs=('poc','nunique'),counties=('county_fips','nunique'),mn=('date','min'),mx=('date','max')).to_string())
print('nulls',df.isna().sum().to_dict(),'negative',int((df.pm25_daily_mean<0).sum()),'duplicates full keys',df.duplicated(['state_fips','county_fips','site_num','poc','date_local']).sum())
for s in [42,53]:
 x=df[df.state_fips==s]
 print('\nstate',s,'by year')
 print(x.assign(year=x.date.dt.year).groupby('year').agg(rows=('date','size'),sites=('site_num','nunique'),counties=('county_fips','nunique'),mean=('pm25_daily_mean','mean'),median=('pm25_daily_mean','median')).to_string())
