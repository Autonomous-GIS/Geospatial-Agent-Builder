import pandas as pd,numpy as np,pathlib,os
D=pd.read_csv(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv');D['date']=pd.to_datetime(D.date_local);loc=['state_fips','county_fips','site_num']
z=D[D.sample_duration=='24-HR BLK AVG'].copy();sd=z.groupby(loc+['date_local'],as_index=False).pm25_daily_mean.mean();sd['year']=pd.to_datetime(sd.date_local).dt.year
core_counts=sd.groupby(loc+['year']).size().unstack('year');core=core_counts[(core_counts[2023]>=300)&(core_counts[2024]>=300)].index
sd=sd.set_index(loc).loc[core].reset_index()
for st in [42,53]:
 a=sd[sd.state_fips==st]
 print(st,'negative',int((a.pm25_daily_mean<0).sum()),'max',a.pm25_daily_mean.max(),'p99',a.pm25_daily_mean.quantile(.99),'site-day mean',a.groupby('year').pm25_daily_mean.mean().to_dict(),'median daily pooled',a.groupby('year').pm25_daily_mean.median().to_dict())
 # per-site median daily levels, average across sites
 piv=a.groupby(loc+['year']).pm25_daily_mean.median().unstack('year');diff=piv[2024]-piv[2023]
 print('site median annual median avg',piv.mean().to_dict(),'change mean',diff.mean(),'median',diff.median(),'negative-change sites',(diff<0).sum())
 # pooled daily mean in strict 24hr; compare site-equal annual
 print('daily count',a.groupby('year').size().to_dict())
