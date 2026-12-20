import pandas as pd, os, numpy as np
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
d=pd.read_csv(p,dtype={'state_fips':str,'county_fips':str,'site_num':str,'poc':str})
w=d[d.state_fips=='53'].copy(); w['date']=pd.to_datetime(w.date_local); w['year']=w.date.dt.year
x=w[w.sample_duration=='24-HR BLK AVG'].copy()
print('n rows negative', (x.pm25_daily_mean<0).sum(), 'min',x.pm25_daily_mean.min())
print('same site/date rows quantile',x.groupby(['site_num','date']).size().value_counts().sort_index().to_dict())
# daily site mean across POC then annual summaries
z=x.groupby(['site_num','county_fips','latitude','longitude','date','year'],as_index=False).pm25_daily_mean.mean()
print('site days',z.groupby('year').size().to_dict(), 'station count',z.groupby('year').site_num.nunique().to_dict())
st=z.groupby(['site_num','county_fips','latitude','longitude','year']).agg(n_days=('pm25_daily_mean','size'),mean=('pm25_daily_mean','mean'),median=('pm25_daily_mean','median'),p95=('pm25_daily_mean',lambda v:v.quantile(.95)),max=('pm25_daily_mean','max'),negative_days=('pm25_daily_mean',lambda v:(v<0).sum())).reset_index()
print(st.to_string(index=False))
