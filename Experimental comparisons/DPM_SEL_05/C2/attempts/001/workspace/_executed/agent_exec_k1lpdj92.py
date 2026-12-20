import pandas as pd, os
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'
df=pd.read_csv(p,dtype={'state_fips':str,'county_fips':str,'site_num':str,'poc':str})
d=df[(df.state_fips=='42') & df.date_local.between('2024-01-01','2024-12-31')]
key=['state_fips','county_fips','site_num','poc','sample_duration','date_local']
print('rows',len(d),'unique full obs key',d[key].drop_duplicates().shape[0],'duplicates',d.duplicated(key,keep=False).sum())
print('monitor IDs',d[['state_fips','county_fips','site_num','poc']].drop_duplicates().shape[0], 'channels duration count',d[['state_fips','county_fips','site_num','poc','sample_duration']].drop_duplicates().shape[0])
print(d.groupby('sample_duration').agg(n=('date_local','size'),sites=('site_num','nunique'),pocs=('poc','nunique'),values=('pm25_daily_mean','count')).to_string())
print('per county eligible rows',d.groupby('county_fips').size().sort_values(ascending=False).head().to_dict())
print('min max',d.pm25_daily_mean.min(),d.pm25_daily_mean.max(),'nonfinite?',(~pd.to_numeric(d.pm25_daily_mean,errors='coerce').map(lambda x: pd.notna(x))).sum())
print('PA any coordinates outside approx',d.latitude.min(),d.latitude.max(),d.longitude.min(),d.longitude.max())