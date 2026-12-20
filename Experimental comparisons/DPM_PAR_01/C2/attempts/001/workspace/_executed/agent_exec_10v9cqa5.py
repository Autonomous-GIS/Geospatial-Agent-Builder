import os,pathlib,pandas as pd,hashlib,json
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); d=pathlib.Path(os.environ['AGENT_DATA_DIR'])
f=d/'pm25_daily.csv'; out=pd.read_csv(w/'pa_pm25_analysis.csv')
print('source rows/sha',sum(1 for _ in f.open())-1,hashlib.sha256(f.read_bytes()).hexdigest())
print('output shape',out.shape,'columns',out.columns.tolist())
print(out.groupby('selection_policy').agg(rows=('source_row_number','size'),min_year=('year','min'),max_year=('year','max'),duration_count=('sample_duration','nunique'),unique_source=('source_row_number','nunique')).to_string())
# Independently recompute policy sensitivity from source.
raw=pd.read_csv(f);raw=raw[(raw.state_fips==42)&raw.date_local.between('2023-01-01','2024-12-31')].copy();raw['date']=pd.to_datetime(raw.date_local);raw['year']=raw.date.dt.year
pol={'24hr_block_average_only':['24-HR BLK AVG'],'1hr_daily_mean_only':['1 HOUR'],'strict_24h_like':['24-HR BLK AVG','24 HOUR'],'24hour_duration_only':['24 HOUR']}
for name,durs in pol.items():
 x=raw[raw.sample_duration.isin(durs)]
 a=x.groupby(['county_fips','site_num','date','year','sample_duration']).pm25_daily_mean.mean().rename('v').reset_index()
 daily=a.groupby(['county_fips','site_num','date','year'],as_index=False).v.mean()
 sy=daily.groupby(['county_fips','site_num','year']).agg(m=('v','mean'),days=('date','nunique'),months=('date',lambda z:z.dt.month.nunique())).reset_index()
 elig=sy[(sy.days>=30)&(sy.months>=9)]
 pair=elig.pivot(index=['county_fips','site_num'],columns='year',values='m').dropna()
 print(name,'eligible',elig.groupby('year').size().to_dict(),'paired',len(pair),'means',pair[[2023,2024]].mean().to_dict(),'delta',(pair[2024]-pair[2023]).mean())
print('policy doc exists', (w/'sampling_policy.md').is_file(),'state valid',json.loads((w/'skill_task_state.json').read_text())['validation'])