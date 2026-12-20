import os,pandas as pd
D=os.environ['AGENT_DATA_DIR']; d=pd.read_csv(D+'/pm25_daily.csv',dtype={'state_fips':str,'county_fips':str,'site_num':str,'poc':str}); d['date']=pd.to_datetime(d.date_local)
p=d[(d.state_fips=='42')&(d.date.dt.year==2024)].copy()
print(p.groupby('sample_duration').agg(rows=('date_local','size'),sites=('site_num',lambda s: len(set(zip(p.loc[s.index,'county_fips'],s)))),distinct_sitepocdays=(None if False else 'date_local','nunique')).to_string())
print('same site,poc,date,duration duplicates',p.duplicated(['state_fips','county_fips','site_num','poc','date_local','sample_duration']).sum())
print(p[p.duplicated(['state_fips','county_fips','site_num','poc','date_local'],keep=False)].sort_values(['county_fips','site_num','poc','date_local']).head(20).to_string(index=False))