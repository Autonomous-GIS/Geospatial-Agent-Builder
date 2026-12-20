import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p,parse_dates=['date_local']); w=d[(d.state_fips==53)&(d.date_local.dt.year==2024)]
# distribution raw rows per physical site/day and per poc
print('site-day row counts',w.groupby(['county_fips','site_num','date_local']).size().value_counts().sort_index().to_dict())
print('per poc site-day rows',w.groupby(['county_fips','site_num','poc','date_local']).size().value_counts().sort_index().to_dict())
print('3+ samples')
sz=w.groupby(['county_fips','site_num','date_local']).size(); idx=sz[sz>=3].index
print(w.set_index(['county_fips','site_num','date_local']).loc[idx].reset_index().head(20).to_string(index=False))
# site stats
sd=w.groupby(['county_fips','site_num','date_local'],as_index=False).agg(x=('pm25_daily_mean','mean'))
site=sd.groupby(['county_fips','site_num']).agg(mean=('x','mean'),days=('x','size')).reset_index()
print(site.to_string(index=False))