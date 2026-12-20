import pandas as pd,numpy as np,pathlib,os,hashlib,json
from datetime import datetime
p=pathlib.Path(os.environ['AGENT_DATA_DIR']); w=pathlib.Path(os.environ['AGENT_WORKSPACE']); w.mkdir(parents=True,exist_ok=True)
D=pd.read_csv(p/'pm25_daily.csv'); D['date']=pd.to_datetime(D.date_local,errors='raise'); D['year']=D.date.dt.year
loc=['state_fips','county_fips','site_num']; states={42:'Pennsylvania',53:'Washington'}
# all parameter-independent invariants
assert D.date.notna().all() and D.date.between('2023-01-01','2024-12-31').all()
assert np.isfinite(D.pm25_daily_mean).all() and D.units.nunique()==1
# Confirm no duplicate sample rows within exact site/POC/date/duration; duration strata intentional
sample_key=loc+['poc','date_local','sample_duration']
dup_in_duration=int(D.duplicated(sample_key,keep=False).sum())
# Bootstrap functions
B=20000; seed=20250308; rng=np.random.default_rng(seed)
def boot_state(a,b):
 n=len(a); ix=rng.integers(0,n,size=(B,n)); aa=a[ix];bb=b[ix]
 return {'mean23_ci':np.quantile(aa.mean(axis=1),[.025,.975]),'mean24_ci':np.quantile(bb.mean(axis=1),[.025,.975]),'change_ci':np.quantile((bb-aa).mean(axis=1),[.025,.975]),'pct_ci':np.quantile(100*(bb-aa).mean(axis=1)/aa.mean(axis=1),[.025,.975])}
def build_series(durs):
 if isinstance(durs,str): durs=[durs]
 z=D[D.sample_duration.isin(durs)].copy()
 # collapse POC/duration rows to one site-day; day receives equal weight in subsequent annual mean
 sd=z.groupby(loc+['date_local'],as_index=False).pm25_daily_mean.mean();sd['year']=pd.to_datetime(sd.date_local).dt.year
 # duration row counts/site days location/year coverage
 ss=sd.groupby(loc+['year']).agg(days=('pm25_daily_mean','size'),annual=('pm25_daily_mean','mean'),months=('date_local',lambda s:pd.to_datetime(s).dt.month.nunique()),annual_median=('pm25_daily_mean','median')).reset_index()
 m=sd.assign(month=pd.to_datetime(sd.date_local).dt.month).groupby(loc+['year','month']).pm25_daily_mean.mean().groupby(level=loc+['year']).mean().rename('month_balanced').reset_index()
 return z,sd,ss.merge(m,on=loc+['year'],how='left')
def make_spec(name,durs,rule,metric='annual',note=''):
 z,sd,s=build_series(durs)
 pv=s.pivot(index=loc,columns='year',values=['days','annual','annual_median','months','month_balanced'])
 valid=pv['annual'][[2023,2024]].notna().all(axis=1)
 if rule=='300': valid &= pv['days'][2023].ge(300)&pv['days'][2024].ge(300)
 elif rule=='60': valid &= pv['days'][2023].ge(60)&pv['days'][2024].ge(60)
 elif rule!='paired_any': raise ValueError(rule)
 sub=pv.loc[valid]; col=metric
 states_data={}
 for st,name_st in states.items():
  mask=sub.index.get_level_values('state_fips')==st; ss=sub.loc[mask]
  a=ss[col][2023].to_numpy(float);b=ss[col][2024].to_numpy(float)
  states_data[st]={'n':len(ss),'a':a,'b':b,'change':b-a,'days23':ss['days'][2023].to_numpy(float),'days24':ss['days'][2024].to_numpy(float),'months_min':int(ss['months'][[2023,2024]].min().min())}
  assert len(a)>1
 out={'spec':name,'duration':'+'.join(durs) if isinstance(durs,list) else durs,'rule':rule,'metric':metric,'note':note,'states':states_data,'sub':sub,'sd':sd,'records':len(z)}
 return out
specs=[
 make_spec('primary_24h_block_ge300','24-HR BLK AVG','300','annual','Paired stable locations; >=300 unique site-days in each year; equal weight locations.'),
 make_spec('24h_block_all_paired','24-HR BLK AVG','paired_any','annual','All locations observed in both years; no completeness threshold; tests sensitivity to sparse coverage.'),
 make_spec('24h_block_plus_24h_ge300',['24-HR BLK AVG','24 HOUR'],'300','annual','Combines two 24-hour duration labels; paired locations and >=300 site-days/year.'),
 make_spec('hourly_daily_summary_ge300','1 HOUR','300','annual','Daily means from hourly samples; separate duration class, paired locations and >=300 site-days/year.'),
 make_spec('primary_equal_month_weights','24-HR BLK AVG','300','month_balanced','Within each site, monthly daily means averaged with equal weight across months.'),
 make_spec('primary_typical_daily_median','24-HR BLK AVG','300','annual_median','Within-site annual median of daily readings, then equal-weight site mean; typical-day sensitivity, not annual mean.'),
]
# primary records and site-year support artifact
primary=specs[0]; sub=primary['sub']; stats=[]; boot_arr={}
for st,stname in states.items():
 q=primary['states'][st]; a=q['a'];b=q['b'];dd=q['change']; bo=boot_state(a,b)
 boot_arr[st]=bo
 stats.append({'region':stname,'state_fips':st,'n_locations':q['n'],'annual_mean_2023_ug_m3':a.mean(),'annual_mean_2023_ci_low':bo['mean23_ci'][0],'annual_mean_2023_ci_high':bo['mean23_ci'][1], 'annual_mean_2024_ug_m3':b.mean(),'annual_mean_2024_ci_low':bo['mean24_ci'][0],'annual_mean_2024_ci_high':bo['mean24_ci'][1], 'change_2024_minus_2023_ug_m3':dd.mean(),'change_ci_low':bo['change_ci'][0],'change_ci_high':bo['change_ci'][1], 'percent_change_vs_2023':100*dd.mean()/a.mean(),'percent_change_ci_low':bo['pct_ci'][0],'percent_change_ci_high':bo['pct_ci'][1], 'mean_site_change_sd':dd.std(ddof=1),'median_site_change':np.median(dd),'locations_decreased':int((dd<0).sum()),'locations_increased':int((dd>0).sum()), 'mean_site_days_2023':q['days23'].mean(),'mean_site_days_2024':q['days24'].mean(),'min_months_covered_any_site_year':q['months_min']})
# differential bootstrap using independent within-state site resampling
qa=primary['states'][42];qb=primary['states'][53]
ia=rng.integers(0,len(qa['change']),size=(B,len(qa['change'])));ib=rng.integers(0,len(qb['change']),size=(B,len(qb['change'])))
diffboot=qa['change'][ia].mean(axis=1)-qb['change'][ib].mean(axis=1)
point=float(qa['change'].mean()-qb['change'].mean());ci=np.quantile(diffboot,[.025,.975])
# append difference row
stats.append({'region':'Pennsylvania minus Washington (difference in changes)','state_fips':'PA_minus_WA','n_locations':None,'annual_mean_2023_ug_m3':None,'annual_mean_2023_ci_low':None,'annual_mean_2023_ci_high':None,'annual_mean_2024_ug_m3':None,'annual_mean_2024_ci_low':None,'annual_mean_2024_ci_high':None,'change_2024_minus_2023_ug_m3':point,'change_ci_low':ci[0],'change_ci_high':ci[1],'percent_change_vs_2023':None,'percent_change_ci_low':None,'percent_change_ci_high':None,'mean_site_change_sd':None,'median_site_change':None,'locations_decreased':None,'locations_increased':None,'mean_site_days_2023':None,'mean_site_days_2024':None,'min_months_covered_any_site_year':None})
regional=pd.DataFrame(stats); regional['units']='ug/m3';regional['analysis']='24-HR BLK AVG; paired fixed locations with >=300 unique days per year; equal location weights'
regional['bootstrap_method']='Percentile cluster bootstrap resampling locations within state; 20,000 replicates; seed 20250308; descriptive site-sampling interval'
regional.to_csv(w/'regional_change.csv',index=False,float_format='%.6f')
# scenario support
rows=[]
for sp in specs:
 dat={}
 for st,stname in states.items():
  q=sp['states'][st];a=q['a'];b=q['b'];d=q['change'];bo=boot_state(a,b)
  dat[st]=(a,b,d,bo,q)
 dval=dat[42][2].mean()-dat[53][2].mean()
 # calculate differential bootstrap and interval, same-site resampling within each region
 ia=rng.integers(0,len(dat[42][2]),size=(B,len(dat[42][2])));ib=rng.integers(0,len(dat[53][2]),size=(B,len(dat[53][2])))
 db=dat[42][2][ia].mean(axis=1)-dat[53][2][ib].mean(axis=1);dci=np.quantile(db,[.025,.975])
 r={'specification':sp['spec'],'duration_class':sp['duration'],'estimand':sp['metric'],'location_coverage_rule':sp['rule'],'meaning':sp['note'],'PA_locations':dat[42][4]['n'],'WA_locations':dat[53][4]['n'],'PA_2023_mean':dat[42][0].mean(),'PA_2024_mean':dat[42][1].mean(),'PA_change':dat[42][2].mean(),'PA_pct_change':100*dat[42][2].mean()/dat[42][0].mean(),'WA_2023_mean':dat[53][0].mean(),'WA_2024_mean':dat[53][1].mean(),'WA_change':dat[53][2].mean(),'WA_pct_change':100*dat[53][2].mean()/dat[53][0].mean(),'PA_minus_WA_change':dval,'difference_ci_low':dci[0],'difference_ci_high':dci[1],'PA_mean_days_2023':dat[42][4]['days23'].mean(),'PA_mean_days_2024':dat[42][4]['days24'].mean(),'WA_mean_days_2023':dat[53][4]['days23'].mean(),'WA_mean_days_2024':dat[53][4]['days24'].mean(),'PA_min_months':dat[42][4]['months_min'],'WA_min_months':dat[53][4]['months_min'],'bootstrap_replicates':B,'bootstrap_seed':seed,'bootstrap_note':'Percentile cluster resampling of locations within each state; descriptive, not state-population or temporal uncertainty.'}
 for pref,st in [('PA',42),('WA',53)]:
  bo=dat[st][3]
  r.update({f'{pref}_change_ci_low':bo['change_ci'][0],f'{pref}_change_ci_high':bo['change_ci'][1]})
 rows.append(r)
# Network composition variant: each year's eligible sites independent and may differ; store in separate one-row scenario
z,sd,s=build_series('24-HR BLK AVG')
net={}
for st in [42,53]:
 sttab=s[s.state_fips==st]; vals={}
 for yr in [2023,2024]:
  v=sttab[(sttab.year==yr)&(sttab.days>=300)]; vals[yr]=v.annual.to_numpy(float)
 net[st]=vals
# unpaired bootstrap year mean difference, then differential of state changes
nboots={}
for st in [42,53]:
 a=net[st][2023];b=net[st][2024]
 ix=rng.integers(0,len(a),size=(B,len(a)));iy=rng.integers(0,len(b),size=(B,len(b)))
 nboots[st]=(b[iy].mean(axis=1)-a[ix].mean(axis=1),a,b)
ndelta=nboots[42][0]-nboots[53][0]; nc=np.quantile(ndelta,[.025,.975])
r={'specification':'changing_network_ge300','duration_class':'24-HR BLK AVG','estimand':'annual mean daily concentration','location_coverage_rule':'Each year separately; >=300 days; location sets may differ','meaning':'Network-composition sensitivity only; unlike paired estimand, additions/removals can contribute to apparent change.','PA_locations_2023':len(net[42][2023]),'PA_locations_2024':len(net[42][2024]),'PA_2023_mean':net[42][2023].mean(),'PA_2024_mean':net[42][2024].mean(),'PA_change':nboots[42][0].mean(),'PA_pct_change':100*nboots[42][0].mean()/net[42][2023].mean(),'WA_locations_2023':len(net[53][2023]),'WA_locations_2024':len(net[53][2024]),'WA_2023_mean':net[53][2023].mean(),'WA_2024_mean':net[53][2024].mean(),'WA_change':nboots[53][0].mean(),'WA_pct_change':100*nboots[53][0].mean()/net[53][2023].mean(),'PA_minus_WA_change':nboots[42][0].mean()-nboots[53][0].mean(),'difference_ci_low':nc[0],'difference_ci_high':nc[1],'bootstrap_replicates':B,'bootstrap_seed':seed,'bootstrap_note':'Independent site resampling within each state-year; composition changes; descriptive only'}
rows.append(r)
support=pd.DataFrame(rows);support.to_csv(w/'comparison_support.csv',index=False,float_format='%.6f')
# site-year support output (all PA/WA primary-duration eligible observations, with site coords)
# include all locations with observations in either year; site annual summaries and counts
_,sdprimary,allseries=build_series('24-HR BLK AVG')
coords=D[D.sample_duration=='24-HR BLK AVG'].groupby(loc).agg(latitude=('latitude','median'),longitude=('longitude','median')).reset_index()
siteout=allseries.merge(coords,on=loc,how='left')
siteout['state_name']=siteout.state_fips.map(states)
siteout['units']='ug/m3'
siteout.to_csv(w/'site_year_support.csv',index=False,float_format='%.6f')
# summary diagnostics
print('regions:',regional[['region','n_locations','annual_mean_2023_ug_m3','annual_mean_2024_ug_m3','change_2024_minus_2023_ug_m3','change_ci_low','change_ci_high','percent_change_vs_2023']].to_string(index=False))
print('comparison delta',point,ci,'bootstrap probs PA decline larger',float((diffboot<0).mean()))
print('specs',support[['specification','PA_locations','WA_locations','PA_change','WA_change','PA_minus_WA_change','difference_ci_low','difference_ci_high']].to_string(index=False))
print('network',net[42][2023].size,net[42][2024].size,net[53][2023].size,net[53][2024].size,'network delta gap',nboots[42][0].mean()-nboots[53][0].mean())
print('workspace files',[(q.name,q.stat().st_size) for q in w.iterdir() if q.is_file()])