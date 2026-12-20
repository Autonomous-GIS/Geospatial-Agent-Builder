import pandas as pd, os
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'; d=pd.read_csv(p)
d['year']=pd.to_datetime(d.date_local).dt.year
t=d[(d.state_fips==12)&(d.county_fips.isin([11,86]))&(d.year==2024)].copy()
print(t.groupby(['county_fips','sample_duration']).agg(rows=('pm25_daily_mean','size'),dates=('date_local','nunique'),sites=('site_num','nunique'),mean=('pm25_daily_mean','mean'),median=('pm25_daily_mean','median'),max=('pm25_daily_mean','max')).to_string())
print('dup key',t.duplicated(['county_fips','site_num','poc','date_local']).sum())
print(t.groupby(['county_fips','site_num','poc','sample_duration']).size().to_string())
print('raw stats',t.groupby('county_fips').pm25_daily_mean.agg(['size','mean','median','std','min','max']).to_string())
