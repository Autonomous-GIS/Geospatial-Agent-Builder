import pandas as pd, pathlib, os
x=pd.read_csv(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv',parse_dates=['date_local']); x=x[(x.state_fips==42)&(x.date_local.dt.year==2024)]
dup=x[x.duplicated(['state_fips','county_fips','site_num','poc','date_local'],keep=False)]
print(dup[['county_fips','site_num','poc','date_local','pm25_daily_mean','sample_duration','observation_count']].head(14).to_string(index=False))
print('duplicate groups by durations')
print(dup.groupby(['sample_duration']).size())
print('identical values among duplicate keys',dup.groupby(['state_fips','county_fips','site_num','poc','date_local']).pm25_daily_mean.nunique().value_counts().to_dict())
