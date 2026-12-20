import pandas as pd, os
f=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'))
fl=f[f.state_fips==12]
print(fl.groupby('sample_duration').agg(rows=('pm25_daily_mean','size'),sites=('site_num',lambda x: x.nunique()),pocs=('poc','nunique'), min=('date_local','min'),max=('date_local','max')).to_string())
print(fl[fl.duplicated(['county_fips','site_num','poc','date_local'],keep=False)].sort_values(['county_fips','site_num','poc','date_local']).head(10).to_string(index=False))
print(fl.groupby('sample_duration').pm25_daily_mean.describe().round(2).to_string())
print('county codes', sorted(fl.county_fips.unique()))
