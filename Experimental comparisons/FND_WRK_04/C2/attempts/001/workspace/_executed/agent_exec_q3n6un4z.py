import pandas as pd,numpy as np,pathlib,os,json
w=pathlib.Path(os.environ['AGENT_WORKSPACE']);p=pathlib.Path(os.environ['AGENT_DATA_DIR'])
D=pd.read_csv(p/'pm25_daily.csv');D['year']=pd.to_datetime(D.date_local).dt.year;loc=['state_fips','county_fips','site_num'];B=20000
rows=[]
for j,mode in enumerate(['negative_values_zeroed','negative_records_excluded']):
 z=D[D.sample_duration=='24-HR BLK AVG'].copy()
 if mode=='negative_values_zeroed': z.loc[z.pm25_daily_mean<0,'pm25_daily_mean']=0.0
 else: z=z[z.pm25_daily_mean>=0]
 sd=z.groupby(loc+['date_local'],as_index=False).pm25_daily_mean.mean();sd['year']=pd.to_datetime(sd.date_local).dt.year;sd['month']=pd.to_datetime(sd.date_local).dt.month
 ss=sd.groupby(loc+['year']).agg(days=('pm25_daily_mean','size'),annual=('pm25_daily_mean','mean'),months=('month','nunique')).reset_index()
 pv=ss.pivot(index=loc,columns='year',values=['days','annual','months'])
 valid=pv['annual'][2023].notna()&pv['annual'][2024].notna()&(pv['days'][2023]>=300)&(pv['days'][2024]>=300)
 qstate={};
 for st in [42,53]:
  q=pv.loc[valid & (pv.index.get_level_values('state_fips')==st)]
  a=q['annual'][2023].to_numpy();b=q['annual'][2024].to_numpy();d=b-a
  qstate[st]=(q,a,b,d)
 rng=np.random.default_rng(20250308+j)
 boots={}
 for st,(q,a,b,d) in qstate.items():
  ix=rng.integers(0,len(d),size=(B,len(d)))
  boots[st]=(b[ix].mean(axis=1)-a[ix].mean(axis=1),100*(b[ix].mean(axis=1)-a[ix].mean(axis=1))/a[ix].mean(axis=1))
  qstate[st]+=(np.quantile(boots[st][0],[.025,.975]),np.quantile(boots[st][1],[.025,.975]))
 na=len(qstate[42][3]);nb=len(qstate[53][3]);ix=rng.integers(0,na,size=(B,na));iy=rng.integers(0,nb,size=(B,nb));diffboot=qstate[42][3][ix].mean(axis=1)-qstate[53][3][iy].mean(axis=1)
 rec={'specification':mode,'duration_class':'24-HR BLK AVG','estimand':'annual','location_coverage_rule':'paired locations; >=300 unique site-days/year after treatment','meaning':'Negative source PM2.5 records are respectively set to zero before site-day averaging or excluded before site-day averaging; primary retains reported values. Sensitivity only, not source QC correction.','PA_locations':len(qstate[42][1]),'WA_locations':len(qstate[53][1]),'PA_2023_mean':qstate[42][1].mean(),'PA_2024_mean':qstate[42][2].mean(),'PA_change':qstate[42][3].mean(),'PA_pct_change':100*qstate[42][3].mean()/qstate[42][1].mean(),'WA_2023_mean':qstate[53][1].mean(),'WA_2024_mean':qstate[53][2].mean(),'WA_change':qstate[53][3].mean(),'WA_pct_change':100*qstate[53][3].mean()/qstate[53][1].mean(),'PA_minus_WA_change':qstate[42][3].mean()-qstate[53][3].mean(),'difference_ci_low':np.quantile(diffboot,.025),'difference_ci_high':np.quantile(diffboot,.975),'bootstrap_replicates':B,'bootstrap_seed':20250308+j,'bootstrap_note':'Percentile cluster resampling of locations within each state; descriptive only.'}
 for pref,st in [('PA',42),('WA',53)]:
  rec[f'{pref}_change_ci_low']=qstate[st][4][0];rec[f'{pref}_change_ci_high']=qstate[st][4][1]
 rows.append(rec)
new=pd.DataFrame(rows);old=pd.read_csv(w/'comparison_support.csv');old=old[~old.specification.isin(new.specification)];out=pd.concat([old,new],ignore_index=True,sort=False)
out['summary_definition']=out['summary_definition'].fillna('Annual mean rows: within-site daily mean by year, then equal-weight average across included sites. Typical-day median uses within-site annual median, then equal-weight locations.')
out['comparison_sign']='PA_minus_WA_change = PA change minus WA change; negative means larger decline in PA.'
out.to_csv(w/'comparison_support.csv',index=False,float_format='%.6f')
wf=w/'workflow.md';t=wf.read_text();t=t.replace('Every alternative in `comparison_support.csv` still has a more negative Pennsylvania change than Washington:', 'Every alternative in `comparison_support.csv` still has a more negative Pennsylvania change than Washington. In a source-value sensitivity, setting negative records to zero or excluding those records before location-day aggregation changes the gap only slightly (to −1.726 and −1.699 µg/m³, respectively):')
t=t.replace('The result is not a claim that every monitor fell:', 'The negative-value sensitivity is not a proposed quality-control correction; the primary estimate retains source values because no flags or censoring rule were supplied. The result is not a claim that every monitor fell:')
wf.write_text(t)
statep=w/'skill_task_state.json';state=json.loads(statep.read_text());state['completed_operations'].append('Tested treatment of negative source values (retain primary; set to zero or exclude as sensitivities); ordering was unchanged.')
state['validation']['negative_value_sensitivity']='Passed: setting negative 24-hour-block records to zero and excluding negative records both retain the larger PA decline.'
statep.write_text(json.dumps(state,indent=2))
print(out[['specification','PA_change','WA_change','PA_minus_WA_change','difference_ci_low','difference_ci_high']].tail(3).to_string(index=False))
