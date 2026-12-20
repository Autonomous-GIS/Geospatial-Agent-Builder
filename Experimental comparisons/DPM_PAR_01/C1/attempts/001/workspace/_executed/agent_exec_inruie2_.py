import pandas as pd,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p)
pa=d[(d.state_fips==42)&d.date_local.str[:4].isin(['2023','2024'])]
print(pa.groupby(['sample_duration','observation_count']).agg(n=('pm25_daily_mean','size'),mean=('pm25_daily_mean','mean'),max=('pm25_daily_mean','max')).to_string())
# duplicated keys distribution combinations duration and values
k=['county_fips','site_num','poc','date_local']
g=pa.groupby(k)
q=g.filter(lambda x:len(x)>1)
print('duplicated records',len(q),'key groups',q.groupby(k).ngroups)
print(q.groupby(['sample_duration','observation_count']).size().sort_values(ascending=False).head(20))
print(q.sort_values(k).head(20).to_string(index=False))
# compare same site-day duration
print('site day counts',pa.groupby(['county_fips','site_num','date_local']).size().describe())
print('annual station availability counts by year')
