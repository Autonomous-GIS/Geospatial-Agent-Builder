import pandas as pd, os
f=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(f);d=d[(d.state_fips==42)&(pd.to_datetime(d.date_local).dt.year.isin([2023,2024]))]
keys=['county_fips','site_num','poc','sample_duration','date_local']
print('duplicate key rows',d.duplicated(keys,keep=False).sum(),'duplicate groups',d[d.duplicated(keys,keep=False)].groupby(keys).ngroups)
print('NA pm25',d.pm25_daily_mean.isna().sum(),'negative', (d.pm25_daily_mean<0).sum())
