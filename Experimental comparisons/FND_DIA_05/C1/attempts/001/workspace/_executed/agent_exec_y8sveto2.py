import pandas as pd,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p,parse_dates=['date_local']); w=d[(d.state_fips==53)&(d.date_local.dt.year==2024)]
print(w.groupby('sample_duration').agg(rows=('site_num','size'),sites=('site_num','nunique'),poc=('poc','nunique'),mean=('pm25_daily_mean','mean'),max=('pm25_daily_mean','max')).to_string())
print('site count by county duration')
print(w.groupby(['county_fips','sample_duration']).agg(rows=('site_num','size'), sites=('site_num','nunique'), pocs=('poc','nunique')).to_string())
# sample repeated site/poc/date
key=['county_fips','site_num','poc','date_local']
g=w.groupby(key).size(); print('duplicate groups', (g>1).sum(),'excess',g.sum()-g.size(),'max multiplicity',g.max())
print(w[w.duplicated(key,keep=False)].sort_values(key).head(15).to_string(index=False))