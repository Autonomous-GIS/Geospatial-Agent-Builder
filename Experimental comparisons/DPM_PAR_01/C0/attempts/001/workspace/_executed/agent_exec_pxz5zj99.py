import pandas as pd,numpy as np,os
raw=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'));raw=raw[raw.state_fips.eq(42)].copy();raw['date_local']=pd.to_datetime(raw.date_local);raw=raw[raw.date_local.dt.year.isin([2023,2024])]; raw['year']=raw.date_local.dt.year
S=['state_fips','county_fips','site_num'];
valid=raw[raw.pm25_daily_mean.notna() & (raw.pm25_daily_mean>=0) & raw.units.eq('Micrograms/cubic meter (LC)')].copy()
# primary all duration, all POC with >=18 count for 1H; priority 24h block then 24h then 1h
x=valid[valid.sample_duration.isin(['1 HOUR','24 HOUR','24-HR BLK AVG']) & (~valid.sample_duration.eq('1 HOUR')|valid.observation_count.ge(18))].copy()
x['pri']=x.sample_duration.map({'24-HR BLK AVG':0,'24 HOUR':1,'1 HOUR':2})
x=x.sort_values('pri').drop_duplicates(S+['poc','date_local'])
# modal poc based total observations each site, same dataset, tie lower poc
counts=x.groupby(S+['poc']).size().reset_index(name='n').sort_values(S+['n','poc'],ascending=[True,True,True,False,True]).drop_duplicates(S)
print('modal pocs stats',counts.poc.value_counts().to_dict())
# all pocs day mean annual
for kind,xx in [('all',x),('modal',x.merge(counts[S+['poc']],on=S+['poc'],how='inner'))]:
 day=xx.groupby(S+['date_local'],as_index=False).pm25_daily_mean.mean(); day['year']=day.date_local.dt.year
 ann=day.groupby(S+['year']).agg(mean=('pm25_daily_mean','mean'),days=('date_local','nunique')).reset_index()
 w=ann.pivot(index=S,columns='year',values='mean'); d=w[2024]-w[2023]
 print(kind,'paired',d.notna().sum(),'delta',d.mean(),'means',w.mean().to_dict())
 # day-weighted across site annual values: paired sites, weight pooled count? compare annually per paired sites, days weighted separately
 countsdays=ann.pivot(index=S,columns='year',values='days'); common=d.dropna().index
 means={yr:np.average(w.loc[common,yr],weights=countsdays.loc[common,yr]) for yr in [2023,2024]}
 print('weighted levels',means,'diff',means[2024]-means[2023])
 # strict 75% days
 cov=countsdays.loc[common]; keep=cov[2023]>=274 and False
 mask=(cov[2023]>=.75*365)&(cov[2024]>=.75*366)
 print('strict',mask.sum(),'delta',d.loc[mask].mean())
