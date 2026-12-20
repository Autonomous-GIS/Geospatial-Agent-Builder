import pandas as pd, numpy as np, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p); w=d[d.state_fips==53].copy(); w['year']=pd.to_datetime(w.date_local).dt.year
print('duration-year',pd.crosstab(w.year,w.sample_duration).to_string())
print('poc counts',w.poc.value_counts().to_dict())
print('records per site/day duplicate keys counts')
keys=['county_fips','site_num','date_local']; print(w.duplicated(keys,keep=False).sum(),'rows duplicate site day; duplicated including poc',w.duplicated(keys+['poc'],keep=False).sum())
print(w.groupby(['year','sample_duration']).pm25_daily_mean.agg(['count','mean','median']).to_string())
print('Unique sites keys',w[['county_fips','site_num']].drop_duplicates().shape[0], 'site+poc',w[['county_fips','site_num','poc']].drop_duplicates().shape[0])
print('site year coverage sorted low')
site=w.groupby(['county_fips','site_num','year']).agg(n=('date_local','nunique'), min_date=('date_local','min'),max_date=('date_local','max'), avg=('pm25_daily_mean','mean'), pocs=('poc','nunique'), dur=('sample_duration','nunique')).reset_index()
print(site.groupby('year').n.describe().to_string())
print(site.sort_values(['year','n']).head(15).to_string(index=False))
print('All dates within WA unique',w.date_local.nunique())