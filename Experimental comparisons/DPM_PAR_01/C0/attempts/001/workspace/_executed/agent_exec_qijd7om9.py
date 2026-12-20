import os,numpy as np,pandas as pd
from pathlib import Path
work=Path(os.environ['AGENT_WORKSPACE']);raw=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv');raw=raw.loc[raw.state_fips.eq(42)].copy();raw['date_local']=pd.to_datetime(raw.date_local,errors='coerce');raw=raw.loc[raw.date_local.dt.year.isin([2023,2024])].copy();raw['year']=raw.date_local.dt.year
site=['state_fips','county_fips','site_num']
valid=raw.loc[raw.units.eq('Micrograms/cubic meter (LC)')&raw.pm25_daily_mean.notna()&np.isfinite(raw.pm25_daily_mean)&raw.pm25_daily_mean.ge(0)&raw.sample_duration.isin(['1 HOUR','24 HOUR','24-HR BLK AVG'])].copy()
def normalized_records(code,priority=None,hourly_min=18,modal=False):
 x=valid.copy()
 if code=='hourly_only_18plus': x=x.loc[x.sample_duration.eq('1 HOUR')&x.observation_count.ge(hourly_min)].copy()
 elif code=='hourly_only_any_count': x=x.loc[x.sample_duration.eq('1 HOUR')].copy()
 else:
  x=x.loc[~x.sample_duration.eq('1 HOUR')|x.observation_count.ge(hourly_min)].copy()
  x['_priority']=x.sample_duration.map(priority)
  x=x.sort_values('_priority',kind='stable').drop_duplicates(site+['poc','date_local'],keep='first').drop(columns='_priority')
 if modal:
  modes=(x.groupby(site+['poc']).size().rename('n').reset_index().sort_values(site+['n','poc'],ascending=[True,True,True,False,True],kind='stable').drop_duplicates(site))
  x=x.merge(modes[site+['poc']],on=site+['poc'],how='inner',validate='many_to_one')
 return x
specs=[('primary_24h_first',{'24-HR BLK AVG':0,'24 HOUR':1,'1 HOUR':2},18,False),('hourly_first',{'1 HOUR':0,'24-HR BLK AVG':1,'24 HOUR':2},18,False),('hourly_only_18plus',None,18,False),('hourly_only_any_count',None,18,False),('primary_modal_poc',{'24-HR BLK AVG':0,'24 HOUR':1,'1 HOUR':2},18,True)]
frames=[]
coords=raw.groupby(site,as_index=False).agg(latitude=('latitude','first'),longitude=('longitude','first'))
for scenario,pri,threshold,modal in specs:
 x=normalized_records(scenario,pri,threshold,modal)
 daily=x.groupby(site+['date_local'],as_index=False).agg(pm25_daily_site_mean=('pm25_daily_mean','mean'),pocs_on_day=('poc','nunique'));daily['year']=daily.date_local.dt.year
 ann=daily.groupby(site+['year'],as_index=False).agg(annual_mean_ug_m3=('pm25_daily_site_mean','mean'),valid_site_days=('date_local','nunique'),mean_pocs_per_valid_day=('pocs_on_day','mean'))
 mi=pd.MultiIndex.from_frame(ann[site+['year']])
 ann['distinct_pocs']=x.groupby(site+['year']).poc.nunique().reindex(mi).to_numpy()
 ann['selected_records']=x.groupby(site+['year']).size().reindex(mi).to_numpy()
 dur=x.pivot_table(index=site+['year'],columns='sample_duration',values='pm25_daily_mean',aggfunc='size',fill_value=0)
 for d,col in [('1 HOUR','selected_1hour_records'),('24 HOUR','selected_24hour_records'),('24-HR BLK AVG','selected_24hr_block_records')]:
  ann[col]=dur[d].reindex(mi,fill_value=0).to_numpy() if d in dur else 0
 ann['scenario']=scenario;ann=ann.merge(coords,on=site,how='left',validate='many_to_one');frames.append(ann)
res=pd.concat(frames,ignore_index=True)
res['calendar_days']=res.year.map({2023:365,2024:366}).astype(int);res['coverage_fraction']=res.valid_site_days/res.calendar_days
res['is_paired_site']=False;res['paired_site_change_2024_minus_2023_ug_m3']=np.nan;res['meets_75pct_both_years']=False
for sc,idx in res.groupby('scenario').groups.items():
 sub=res.loc[idx];means=sub.pivot(index=site,columns='year',values='annual_mean_ug_m3');days=sub.pivot(index=site,columns='year',values='valid_site_days')
 common=means.dropna(subset=[2023,2024]).index;delta=means.loc[common,2024]-means.loc[common,2023];ok=(days.loc[common,2023]>=.75*365)&(days.loc[common,2024]>=.75*366)
 dm=delta.to_dict();om=ok.to_dict();keys=pd.MultiIndex.from_frame(res.loc[idx,site])
 res.loc[idx,'is_paired_site']=[k in dm for k in keys];res.loc[idx,'paired_site_change_2024_minus_2023_ug_m3']=[dm.get(k,np.nan) for k in keys];res.loc[idx,'meets_75pct_both_years']=[bool(om.get(k,False)) for k in keys]
for c,n in [('state_fips',2),('county_fips',3),('site_num',4)]:res[c]=res[c].map(lambda v:f'{int(v):0{n}d}')
cols=['scenario','state_fips','county_fips','site_num','latitude','longitude','year','annual_mean_ug_m3','valid_site_days','calendar_days','coverage_fraction','distinct_pocs','mean_pocs_per_valid_day','selected_records','selected_1hour_records','selected_24hour_records','selected_24hr_block_records','is_paired_site','paired_site_change_2024_minus_2023_ug_m3','meets_75pct_both_years']
res=res[cols].sort_values(['scenario','county_fips','site_num','year']).reset_index(drop=True)
out=work/'pa_pm25_analysis.csv';res.to_csv(out,index=False,float_format='%.6f')
print('wrote',out,'rows',len(res),'bytes',out.stat().st_size,'unique keys',not res.duplicated(['scenario','state_fips','county_fips','site_num','year']).any())
for sc,g in res.groupby('scenario',sort=False):
 w=g.pivot(index=['state_fips','county_fips','site_num'],columns='year',values='annual_mean_ug_m3');d=(w[2024]-w[2023]).dropna();ok=g[g.meets_75pct_both_years].pivot(index=['state_fips','county_fips','site_num'],columns='year',values='annual_mean_ug_m3');d75=(ok[2024]-ok[2023]).dropna()
 print(sc,'pairs',len(d),'means',w.loc[d.index,2023].mean().round(3),w.loc[d.index,2024].mean().round(3),'delta',round(d.mean(),3),'median',round(d.median(),3),'declines',int((d<0).sum()),'75pair',len(d75),'75delta',round(d75.mean(),3) if len(d75) else None)
