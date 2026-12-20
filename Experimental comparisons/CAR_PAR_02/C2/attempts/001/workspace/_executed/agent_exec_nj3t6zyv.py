import os,pandas as pd
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(r/'pm25_daily.csv'); d=d[(d.state_fips==53)&pd.to_datetime(d.date_local).dt.year.eq(2024)&(d.sample_duration=='24-HR BLK AVG')]
print(len(d),d.pm25_daily_mean.describe(percentiles=[.01,.5,.95,.99]).to_dict(),d.pm25_daily_mean.min(),d.pm25_daily_mean.max())
print('sites',d.groupby(['county_fips','site_num']).agg(n=('pm25_daily_mean','size'), days=('date_local','nunique'), mean=('pm25_daily_mean','mean'), lat=('latitude','first'),lon=('longitude','first')).sort_values('mean').to_string())
print('missing keys',d.isna().sum().to_dict(), 'dups', d.duplicated(['state_fips','county_fips','site_num','poc','date_local']).sum())