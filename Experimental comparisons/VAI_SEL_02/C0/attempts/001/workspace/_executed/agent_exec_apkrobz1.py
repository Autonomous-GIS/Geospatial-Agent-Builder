import pandas as pd,os,numpy as np
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p,dtype={'state_fips':str,'county_fips':str,'site_num':str,'poc':str}); w=d[(d.state_fips=='53')&(d.sample_duration=='24-HR BLK AVG')].copy();w['date']=pd.to_datetime(w.date_local);w['year']=w.date.dt.year
z=w.groupby(['state_fips','county_fips','site_num','latitude','longitude','date','year'],as_index=False).pm25_daily_mean.mean()
s=z.groupby(['state_fips','county_fips','site_num','latitude','longitude','year']).agg(n_days=('date','size'),mean=('pm25_daily_mean','mean'),med=('pm25_daily_mean','median')).reset_index()
piv=s.pivot(index=['state_fips','county_fips','site_num','latitude','longitude'],columns='year',values=['n_days','mean','med'])
print('unique stations',s.groupby('year').size().to_dict(), 'matched',piv.dropna(subset=[('mean',2023),('mean',2024)]).shape[0])
a=piv.dropna(subset=[('mean',2023),('mean',2024)]).copy(); delta=a[('mean',2024)]-a[('mean',2023)]
print('station means equal weighted years',a[('mean',2023)].mean(),a[('mean',2024)].mean(),'delta',delta.mean(),'median delta',delta.median(),'lower', (delta<0).sum(),'pct delta', (a[('mean',2024)].mean()/a[('mean',2023)].mean()-1)*100)
print('mean annual all site-day records',z.groupby('year').pm25_daily_mean.mean().to_dict())
print('mean per-station all 19 each',s.groupby('year').mean(numeric_only=True).to_string())
print('record sites',s.groupby('year').size(), 'rows',z.groupby('year').size())
print('unmatched',piv[piv[('mean',2023)].isna() | piv[('mean',2024)].isna()][[('mean',2023),('mean',2024)]].to_string())
