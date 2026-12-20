import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p); d['date_local']=pd.to_datetime(d.date_local); x=d[(d.state_fips==48)&d.county_fips.isin([201,453])&(d.date_local.dt.year==2024)]
print(x.groupby(['county_fips','sample_duration']).agg(rows=('pm25_daily_mean','size'),sites=('site_num','nunique'),pocs=('poc','nunique'),mean=('pm25_daily_mean','mean'),median=('pm25_daily_mean','median')).round(3).to_string())
print('\nsite/poc/duration rows')
print(x.groupby(['county_fips','site_num','poc','sample_duration']).agg(n=('pm25_daily_mean','size'),days=('date_local','nunique'),mean=('pm25_daily_mean','mean')).to_string())