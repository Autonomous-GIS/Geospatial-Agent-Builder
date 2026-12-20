import os,pandas as pd,numpy as np
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(p,parse_dates=['date_local']); w=df[df.state_fips==53].copy(); w['year']=w.date_local.dt.year
for dur,g in w.groupby('sample_duration'):
 print('\n',dur, 'rows/year',g.groupby('year').size().to_dict(),'unique series/year',g.groupby('year').apply(lambda x:x[['county_fips','site_num','poc']].drop_duplicates().shape[0]).to_dict())
 print('site IDs', sorted(g[['county_fips','site_num']].drop_duplicates().apply(lambda r:f"{int(r.county_fips)}-{int(r.site_num)}",axis=1).unique()))
# 1 hr series matched
x=w[w.sample_duration.eq('1 HOUR')].copy()
keys=['county_fips','site_num','poc']
sy=x.groupby(keys+['year']).agg(n_days=('pm25_daily_mean','size'),mean=('pm25_daily_mean','mean'),median=('pm25_daily_mean','median'),n_ge18=('observation_count',lambda s:(s>=18).sum()),frac_ge18=('observation_count',lambda s:(s>=18).mean()),lat=('latitude','first'),lon=('longitude','first'))
wide=sy.unstack('year')
print('n series both years',sum(wide['mean'][[2023,2024]].notna().all(axis=1)))
print('series count',len(sy), 'by year',sy.reset_index().groupby('year').size().to_dict())
print('poc per physical site max',x.groupby(['county_fips','site_num']).poc.nunique().max(),'multi',x.groupby(['county_fips','site_num']).poc.nunique().gt(1).sum())
print('series incomplete counts min median max',sy.n_days.min(),sy.n_days.median(),sy.n_days.max())
print('coordinates unique site',x.groupby(['county_fips','site_num']).agg(lat_n=('latitude','nunique'),lon_n=('longitude','nunique')).query('lat_n>1 or lon_n>1').shape[0])
# list site summary yearly paired stats for selected thresholds, raw and >=18 hourly days (annual means computed on daily rows passing count)
for th in [1,18]:
 xx=x[(x.observation_count>=th)]
 ss=xx.groupby(keys+['year']).pm25_daily_mean.agg(['mean','size']).reset_index()
 ww=ss.pivot(index=keys,columns='year',values='mean').dropna()
 print('th',th,'paired series',len(ww),'means each-year site-balanced',ww[[2023,2024]].mean().to_dict(),'delta', (ww[2024]-ww[2023]).mean(),'median site delta',(ww[2024]-ww[2023]).median())
