import pandas as pd, os
x=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'))
w=x[(x.state_fips==53)&(x.date_local.str.startswith('2024'))]
b=w[w.sample_duration=='24-HR BLK AVG']
print('rows',len(b),'site-days',b.groupby(['county_fips','site_num','date_local']).size().shape[0], 'duplicate site-days', b.duplicated(['county_fips','site_num','date_local']).sum())
print(b[b.duplicated(['county_fips','site_num','date_local'],False)].sort_values(['county_fips','site_num','date_local']).head(20).to_string(index=False))
print('county listing')
print(b.groupby('county_fips').agg(rows=('pm25_daily_mean','size'),sites=('site_num','nunique'),mean=('pm25_daily_mean','mean'),max=('pm25_daily_mean','max'), dates=('date_local','nunique'), first=('date_local','min'),last=('date_local','max')).to_string())