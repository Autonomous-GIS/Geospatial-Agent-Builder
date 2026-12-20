import os,pathlib,pandas as pd,numpy as np,json
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); DROOT=pathlib.Path(os.environ['AGENT_DATA_DIR'])
d=pd.read_csv(DROOT/'pm25_daily.csv'); d=d[d.state_fips.eq(42)].copy(); d['date']=pd.to_datetime(d.date_local); d['year']=d.date.dt.year
c=pd.read_csv(W/'pa_monitor_comparison.csv')
# Replace invalid cross-year exact date intersection diagnostics with day-of-year matching (descriptive only).
shared=[]; un23=[]; un24=[]
for _,r in c.iterrows():
  g=d[(d.county_fips==r.county_fips)&(d.site_num==r.site_num)&(d.poc==r.poc)&(d.sample_duration==r.sample_duration)]
  a=set(g[g.year==2023].date.dt.strftime('%m-%d')); b=set(g[g.year==2024].date.dt.strftime('%m-%d'))
  shared.append(len(a&b)); un23.append(len(a-b)); un24.append(len(b-a))
for col in ['common_calendar_dates','unmatched_dates_2023','unmatched_dates_2024']:
  if col in c: c=c.drop(columns=col)
c['shared_month_day_of_year_count']=shared
c['unmatched_month_days_2023']=un23
c['unmatched_month_days_2024']=un24
# Place shared date diagnostics after duration/cadence fields
order=list(c.columns)
# Check no duplicate keys and eligible status
assert len(c)==82 and c.supported_by_screen.all()
assert c.duplicated(['state_fips','county_fips','site_num','poc','sample_duration']).sum()==0
c.to_csv(W/'pa_monitor_comparison.csv',index=False,float_format='%.6f')
# Summary supported sites by county
site_summary=c.groupby(['site_id','county_name']).agg(strata=('sample_duration','size'),durations=('sample_duration',lambda x:';'.join(sorted(set(x)))),pocs=('poc',lambda x:';'.join(map(str,sorted(set(x)))))).reset_index()
print('sites',len(site_summary))
print(site_summary.to_string(index=False))
print('\nconcentration change summaries by duration')
print(c.groupby('sample_duration').mean_change_2024_minus_2023.agg(['count','mean','median','min','max']).to_string())
print('\nall changes range',c.mean_change_2024_minus_2023.min(),c.mean_change_2024_minus_2023.max())
# common-stratum exclusion breakdown derived from source data using the screen logic
from collections import Counter
records=[]
for (county,site,poc,dur),g in d.groupby(['county_fips','site_num','poc','sample_duration']):
  yr={}
  for y,gy in g.groupby('year'):
    dates=gy.date.drop_duplicates().sort_values(); gaps=dates.diff().dt.days.dropna(); mode=int(gaps.mode().min()) if len(gaps) else 0
    n=len(dates); months=dates.dt.month.nunique(); expected=int(np.ceil((365+(y==2024))/mode)) if mode else 0
    yr[y]=(mode,n,months,n/expected if expected else 0)
  if 2023 in yr and 2024 in yr:
    a,b=yr[2023],yr[2024]
    fails=[]
    if a[0]!=b[0]: fails.append('modal cadence differs')
    if min(a[3],b[3])<.8: fails.append('less than 80% of modal-cadence expected records')
    if a[2]<12 or b[2]<12: fails.append('not all 12 months represented')
    if not fails: fails=['PASS']
    records.append({'county':county,'site':site,'poc':poc,'duration':dur,'fail':fails})
ct=Counter(x for r in records for x in r['fail'])
print('\ncommon',len(records),'fail reason counts nonexclusive',dict(ct))
# independent recomputation first and selected rows
for _,r in c.iloc[[0,len(c)//2,-1]].iterrows():
  g=d[(d.county_fips==r.county_fips)&(d.site_num==r.site_num)&(d.poc==r.poc)&(d.sample_duration==r.sample_duration)]
  m={y:g[g.year==y].pm25_daily_mean.mean() for y in [2023,2024]}
  print('trace',r.site_id,r.poc,r.sample_duration, m, 'csv',r.mean_2023,r.mean_2024,'delta',m[2024]-m[2023])
# candidate listing compact sites / duration
print('by duration',c.groupby('sample_duration').agg(rows=('site_id','size'),sites=('site_id','nunique'),mean_delta=('mean_change_2024_minus_2023','mean'),median_delta=('mean_change_2024_minus_2023','median')).to_dict('index'))
