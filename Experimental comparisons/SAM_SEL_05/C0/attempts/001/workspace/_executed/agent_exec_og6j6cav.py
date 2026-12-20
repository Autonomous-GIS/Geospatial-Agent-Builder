import os,pandas as pd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p);d['date']=pd.to_datetime(d.date_local); d=d[(d.date.dt.year==2024)&(d.state_fips==53)&(d.county_fips==33)]
print('site-year record summaries')
print(d.groupby('site_num').agg(rows=('date','size'),unique_days=('date','nunique'),pocs=('poc','nunique'),obs_min=('date','min'),obs_max=('date','max'),mean=('pm25_daily_mean','mean'), sd=('pm25_daily_mean','std')).to_string())
print('site-poc',d.groupby(['site_num','poc']).agg(rows=('date','size'),days=('date','nunique'),mean=('pm25_daily_mean','mean')).to_string())
print('duplicates same site date',d.duplicated(['site_num','date']).sum()); print(d[d.duplicated(['site_num','date'],keep=False)].sort_values(['site_num','date']).head(20).to_string(index=False))
