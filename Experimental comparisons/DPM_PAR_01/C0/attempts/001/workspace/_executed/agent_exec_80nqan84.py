# calculate scenario summaries
import pandas as pd,numpy as np,os
raw=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')); raw=raw[raw.state_fips.eq(42)].copy(); raw['date_local']=pd.to_datetime(raw.date_local);raw['year']=raw.date_local.dt.year
S=['state_fips','county_fips','site_num']; base=raw[raw.units.eq('Micrograms/cubic meter (LC)')&raw.pm25_daily_mean.notna()&np.isfinite(raw.pm25_daily_mean)&raw.pm25_daily_mean.ge(0)].copy()
def build(mode,modal=False):
 x=base.copy()
 if mode=='hourly18':x=x[x.sample_duration.eq('1 HOUR')&x.observation_count.ge(18)]
 elif mode=='hourlyany':x=x[x.sample_duration.eq('1 HOUR')]
 elif mode=='24only':x=x[x.sample_duration.isin(['24-HR BLK AVG','24 HOUR'])]
 else:
  x=x[x.sample_duration.isin(['1 HOUR','24 HOUR','24-HR BLK AVG'])];x=x[~x.sample_duration.eq('1 HOUR')|x.observation_count.ge(18)]
  pri={'24first':{'24-HR BLK AVG':0,'24 HOUR':1,'1 HOUR':2},'hourfirst':{'1 HOUR':0,'24-HR BLK AVG':1,'24 HOUR':2}}[mode];x['pri']=x.sample_duration.map(pri);x=x.sort_values('pri').drop_duplicates(S+['poc','date_local'])
 if modal:
  counts=x.groupby(S+['poc']).size().reset_index(name='n').sort_values(S+['n','poc'],ascending=[True,True,True,False,True]).drop_duplicates(S);x=x.merge(counts[S+['poc']],on=S+['poc'],how='inner')
 daily=x.groupby(S+['date_local']).agg(pm25=('pm25_daily_mean','mean'),poc_n=('poc','nunique')).reset_index();daily['year']=daily.date_local.dt.year
 ann=daily.groupby(S+['year']).agg(mean=('pm25','mean'),days=('date_local','nunique')).reset_index();w=ann.pivot(index=S,columns='year',values='mean');ds=ann.pivot(index=S,columns='year',values='days');delta=w[2024]-w[2023];mask=(ds[2023]>=.75*365)&(ds[2024]>=.75*366)
 return x,daily,ann,w,ds,delta,mask
for label,mode,modal in [('primary','24first',False),('duration_priority_alt','hourfirst',False),('hourly_18plus','hourly18',False),('24h_only','24only',False),('allow_partial_hourly','hourlyany',False),('modal_poc','24first',True)]:
 x,d,a,w,days,delta,mask=build(mode,modal); c=w.dropna().index
 print(label,'rawsel',len(x),'site-days',len(d),'paired',len(c),'means',w.loc[c,[2023,2024]].mean().round(3).to_dict(),'delta',round(float(delta.mean()),3),'median',round(float(delta.median()),3),'decline',int((delta<0).sum()),'change75',round(float(delta[mask].mean()),3),'n75',int(mask.sum()),'meanDays',days.mean().round(1).to_dict())
 if label=='primary':
  print('weighted levels',np.average(w.loc[c,2023],weights=days.loc[c,2023]),np.average(w.loc[c,2024],weights=days.loc[c,2024]),'weighted delta',np.average(w.loc[c,2024],weights=days.loc[c,2024])-np.average(w.loc[c,2023],weights=days.loc[c,2023]))
  print('range',delta.min(),delta.max(),'relative',100*(w.loc[c,2024].mean()/w.loc[c,2023].mean()-1))
