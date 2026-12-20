import pandas as pd,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p,parse_dates=['date_local']); w=d[(d.state_fips==53)&(d.date_local.dt.year==2024)]
key=['county_fips','site_num','poc','date_local']; sizes=w.groupby(key).size(); print('duplicate groups',int((sizes>1).sum()),'excess',int(sizes.sum()-len(sizes)),'max mult',int(sizes.max()))
print('repeated group examples')
print(w[w.duplicated(key,keep=False)].sort_values(key).head(12).to_string(index=False))
# site-day rows distribution
sd=w.groupby(['county_fips','site_num','date_local']).agg(n=('pm25_daily_mean','size'),mean=('pm25_daily_mean','mean'),max=('pm25_daily_mean','max')).reset_index()
print('site-days',len(sd),'multi rows',sum(sd.n>1),'max rows/day',sd.n.max())
print('top values')
print(sd.sort_values('max',ascending=False).head(12).to_string(index=False))