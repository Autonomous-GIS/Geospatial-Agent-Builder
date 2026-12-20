import pandas as pd,numpy as np, os
f=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); raw=pd.read_csv(f); raw=raw[(raw.state_fips==42)&raw.date_local.str.startswith(('2023','2024'))].copy(); raw['date_local']=pd.to_datetime(raw.date_local); raw['year']=raw.date_local.dt.year
site=['state_fips','county_fips','site_num']
# create options function, choose one duration per POC/day using priority, then site-date average POCs
base=raw[raw.units.eq('Micrograms/cubic meter (LC)') & raw.pm25_daily_mean.notna() & np.isfinite(raw.pm25_daily_mean) & (raw.pm25_daily_mean>=0)].copy()

def get_daily(mode='blend24', minhour=18, modal=False):
 x=base.copy()
 if mode=='hourly': x=x[x.sample_duration.eq('1 HOUR') & (x.observation_count>=minhour)]
 elif mode=='hourly_any': x=x[x.sample_duration.eq('1 HOUR')]
 elif mode=='24h': x=x[x.sample_duration.isin(['24-HR BLK AVG','24 HOUR'])]
 elif mode.startswith('blend'):
  x=x[x.sample_duration.isin(['1 HOUR','24 HOUR','24-HR BLK AVG'])]
  x=x[(~x.sample_duration.eq('1 HOUR')) | x.observation_count.ge(minhour)]
  # priority
  priorities= {'blend24':{'24-HR BLK AVG':0,'24 HOUR':1,'1 HOUR':2}, 'blendhour':{'1 HOUR':0,'24-HR BLK AVG':1,'24 HOUR':2}}
  pri=priorities[mode]
  x['pri']=x.sample_duration.map(pri)
  x=x.sort_values('pri').drop_duplicates(site+['poc','date_local'],keep='first')
 if modal:
  # modal of rows after quality filtering and duration de-dup, per site; tie smallest POC
  counts=x.groupby(site+['poc']).date_local.nunique().reset_index(name='n')
  counts=counts.sort_values(site+['n','poc'],ascending=[True,True,True,False,True]).drop_duplicates(site)
  x=x.merge(counts[site+['poc']],on=site+['poc'],how='inner')
 # site-day mean across distinct POCs
 daily=x.groupby(site+['date_local'],as_index=False).pm25_daily_mean.mean()
 daily['year']=daily.date_local.dt.year
 return daily

opts=['blend24','blendhour','hourly','hourly_any','24h']
for o in opts:
 daily=get_daily(o)
 ann=daily.groupby(site+['year']).agg(mean=('pm25_daily_mean','mean'),days=('date_local','nunique')).reset_index()
 w=ann.pivot(index=site,columns='year',values='mean').dropna()
 d=w[2024]-w[2023]
 print('\n',o,'siteyear',len(ann), 'paired sites',len(w),'delta site-equal',d.mean(),'median',d.median(), 'means',w[[2023,2024]].mean().to_dict())
 print('days',ann.groupby('year').days.describe(percentiles=[.1,.5,.9]).round(1).to_dict())
 cov=ann.pivot(index=site,columns='year',values='days').dropna()
 valid=cov[(cov[2023]>=.75*365)&(cov[2024]>=.75*366)]
 print('75% pairs',len(valid), 'delta', (w.loc[valid.index,2024]-w.loc[valid.index,2023]).mean() if len(valid) else None)
