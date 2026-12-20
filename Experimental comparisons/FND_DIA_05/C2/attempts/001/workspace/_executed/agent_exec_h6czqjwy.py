import os,pathlib,pandas as pd
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'; d=pd.read_csv(p); w=d[(d.state_fips==53)&d.date_local.str.startswith('2024')]
q=w[w.sample_duration!='1 HOUR']
print(q.groupby(['county_fips','site_num','poc','sample_duration']).agg(n=('date_local','size'),days=('date_local','nunique'),first=('date_local','min'),last=('date_local','max'),mean=('pm25_daily_mean','mean'),max=('pm25_daily_mean','max')).round(2).to_string())
print('\ncounty support site-days');print(q.groupby('county_fips').agg(rows=('date_local','size'),days=('date_local','nunique'),sites=('site_num','nunique'),site_poc=('poc',lambda x:0)).to_string())
