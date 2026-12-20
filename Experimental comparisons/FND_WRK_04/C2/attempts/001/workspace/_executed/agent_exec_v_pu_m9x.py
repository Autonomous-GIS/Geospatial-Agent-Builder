import pandas as pd,numpy as np,pathlib,os,json,hashlib
from collections import OrderedDict
D=pd.read_csv(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv')
D['date']=pd.to_datetime(D.date_local,errors='raise'); D['year']=D.date.dt.year
loc=['state_fips','county_fips','site_num']
# Use single, explicitly specified 24-hour block average method for primary

def prep(durs):
 z=D[D.sample_duration.isin(durs)].copy()
 # one site-day: average concurrent POCs / rows, without weighting days by number of POCs
 sd=z.groupby(loc+['date_local'],as_index=False).pm25_daily_mean.mean();sd['year']=pd.to_datetime(sd.date_local).dt.year
 sums=sd.groupby(loc+['year']).agg(days=('pm25_daily_mean','size'),annual=('pm25_daily_mean','mean'),months=('date_local',lambda a:pd.to_datetime(a).dt.month.nunique())).reset_index()
 # monthly-balanced annual estimate at location: equal mean of available monthly means
 mon=sd.assign(month=pd.to_datetime(sd.date_local).dt.month).groupby(loc+['year','month']).pm25_daily_mean.mean().groupby(level=[0,1,2,3]).mean().rename('month_balanced')
 sums=sums.merge(mon.reset_index(),on=loc+['year'],how='left')
 return z,sd,sums

def estimate(durs,rule='300',monthly=False):
 z,sd,s=prep(durs)
 pv=s.pivot(index=loc,columns='year',values=['annual','days','months','month_balanced'])
 # force common 2023,24
 valid=pv['annual'][[2023,2024]].notna().all(axis=1)
 if rule=='300': valid &= (pv['days'][2023]>=300)&(pv['days'][2024]>=300)
 elif rule=='60': valid &= (pv['days'][2023]>=60)&(pv['days'][2024]>=60)
 elif rule not in ('all','allpaired'): raise ValueError
 sub=pv.loc[valid]
 metric='month_balanced' if monthly else 'annual'
 y23=sub[metric][2023]; y24=sub[metric][2024]; dif=y24-y23
 rs=[]
 for st in [42,53]:
  ii=y23.index.get_level_values(0)==st; a=y23[ii].values;b=y24[ii].values;dd=dif[ii].values
  rs.append({'state_fips':st,'n_locations':len(dd),'mean_2023':a.mean(),'mean_2024':b.mean(),'change':dd.mean(),'percent_change':100*dd.mean()/a.mean(),'sd_site_change':dd.std(ddof=1),'median_site_change':np.median(dd),'n_decreased':int((dd<0).sum()),'n_increased':int((dd>0).sum()),'n_days_2023_mean':pv.loc[valid & (pv.index.get_level_values(0)==st),'days'][2023].mean(),'n_days_2024_mean':pv.loc[valid & (pv.index.get_level_values(0)==st),'days'][2024].mean(),'months_min':int(sub.loc[sub.index.get_level_values(0)==st]['months'][[2023,2024]].min().min())})
 return sub,rs
specs=[('primary_24hr_block_300','24-HR BLK AVG','300',False),('24hr_block_allpaired','24-HR BLK AVG','all',False),('24hr_block_60','24-HR BLK AVG','60',False),('24hr_mixed_300',['24-HR BLK AVG','24 HOUR'],'300',False),('hourly_daily_300','1 HOUR','300',False),('primary_month_balanced','24-HR BLK AVG','300',True)]
for name,dur,rule,mb in specs:
 sub,rs=estimate(dur,rule,mb)
 by={r['state_fips']:r for r in rs}; print('\n',name,'n',{k:v['n_locations'] for k,v in by.items()})
 for k,v in by.items(): print(k,{a:round(v[a],4) for a in ['mean_2023','mean_2024','change','percent_change','sd_site_change','median_site_change','n_decreased','n_increased','n_days_2023_mean','n_days_2024_mean','months_min']})
 print('PA-WA differential',by[42]['change']-by[53]['change'])
