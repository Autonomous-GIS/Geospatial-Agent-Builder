import os, pandas as pd
W=os.environ['AGENT_WORKSPACE']
f=os.path.join(W,'site_coverage.csv')
v=pd.read_csv(f, dtype={'state_fips':str,'county_fips':str,'site_num':str,'site_id':str,'comparison_poc':str,'qualifying_pocs':str})
v['n_qualifying_pocs']=v.n_qualifying_pocs.fillna(0).astype(int)
v.to_csv(f,index=False)
print(open(f).read().splitlines()[1])
# source QA facts
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
d=pd.read_csv(p,dtype=str); d['state_fips']=d.state_fips.str.zfill(2); pa=d[d.state_fips=='42'].copy(); pa['date']=pd.to_datetime(pa.date_local,errors='coerce'); pa['value']=pd.to_numeric(pa.pm25_daily_mean,errors='coerce')
print('rows',len(pa),'date range',pa.date.min(),pa.date.max(),'invalid date',pa.date.isna().sum(),'null num',pa.value.isna().sum(),'negative',int((pa.value<0).sum()),'maximum',pa.value.max())
print('durations by year',pd.crosstab(pa.sample_duration,pa.date.dt.year).to_string())
print('duplicates keyed date duration',pa.duplicated(['county_fips','site_num','poc','date_local','sample_duration']).sum())
print('site-poc-date exact cross durations duplicates',pa.duplicated(['county_fips','site_num','poc','date_local'],keep=False).sum())
