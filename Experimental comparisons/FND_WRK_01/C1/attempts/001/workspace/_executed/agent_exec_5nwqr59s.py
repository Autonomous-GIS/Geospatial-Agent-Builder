import os,pandas as pd
D=os.environ['AGENT_DATA_DIR']; df=pd.read_csv(os.path.join(D,'pm25_daily.csv'),dtype={'state_fips':str,'county_fips':str,'site_num':str,'poc':str})
w=df[(df.state_fips=='53') & (pd.to_datetime(df.date_local).dt.year==2024)]
key=['state_fips','county_fips','site_num','poc','date_local']
d=w[w.duplicated(key,keep=False)].sort_values(key)
print(d[key+['latitude','longitude','pm25_daily_mean','observation_count','sample_duration']].head(30).to_string(index=False))
print('duplicate by all except val counts',d.groupby(key).size().value_counts().to_dict())
