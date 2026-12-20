import os,pandas as pd
D=os.environ['AGENT_DATA_DIR']; d=pd.read_csv(D+'/pm25_daily.csv',dtype={'state_fips':str,'county_fips':str,'site_num':str,'poc':str}); d['date']=pd.to_datetime(d.date_local,errors='coerce')
p=d[(d.state_fips=='42')&(d.date.dt.year==2024)]
print('rows',len(p),'dup complete',p.duplicated().sum(),'duplicate obs key',p.duplicated(['state_fips','county_fips','site_num','poc','date_local']).sum())
print('units',p.units.value_counts().to_dict(),'duration',p.sample_duration.value_counts().to_dict())
print('vals',p.pm25_daily_mean.describe(percentiles=[.01,.5,.99]).to_dict(),'neg',sum(p.pm25_daily_mean<0),'zero',sum(p.pm25_daily_mean==0))
print('count obs',p.observation_count.describe().to_dict(),'values',p.observation_count.value_counts().head(10).to_dict())
print('day frequencies',p.date_local.min(),p.date_local.max(),'year date count',p.date_local.nunique())
# duplicate physical site same day measurements / site date counts
sd=p.groupby(['county_fips','site_num','date_local']).size()
print('site-day rowcount dist',sd.value_counts().sort_index().to_dict(),'max',sd.max(),'site-days',len(sd))
print('county coverage',p.groupby('county_fips').agg(rows=('date_local','size'),site=('site_num','nunique'),site_days=('date_local','nunique')).to_string())
