import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p)
d=d[(d.state_fips==42)&(d.county_fips==3)].copy(); d['date_local']=pd.to_datetime(d.date_local,errors='coerce')
d=d[(d.date_local.dt.year==2024)&d.sample_duration.isin(['24 HOUR','24-HR BLK AVG'])].copy()
d['pm25_daily_mean']=pd.to_numeric(d.pm25_daily_mean,errors='coerce'); d=d[d.pm25_daily_mean.notna()]
site_day=d.groupby(['site_num','date_local'],as_index=False).agg(value=('pm25_daily_mean','mean'),n=('pm25_daily_mean','size'))
site_day['quarter']=site_day.date_local.dt.quarter
print('rows valid',len(d),'site-days',len(site_day))
for s,g in site_day.groupby('site_num'):
 print(s,'days',len(g),'coverage',len(g)/366*100,'mean',g.value.mean(),'minmax',g.value.min(),g.value.max(),'q',g.groupby('quarter').size().to_dict())
