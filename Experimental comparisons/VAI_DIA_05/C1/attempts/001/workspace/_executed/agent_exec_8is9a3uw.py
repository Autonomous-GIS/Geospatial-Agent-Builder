import pandas as pd, os, json
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'
d=pd.read_csv(p,low_memory=False)
print('shape',d.shape,'years',d.date_local.min(),d.date_local.max(),'units',d.units.value_counts().head().to_dict(),'duration',d.sample_duration.value_counts().head().to_dict())
print('missing',d.isna().sum().to_dict())
for county in [11,86]:
 x=d[(d.state_fips==12)&(d.county_fips==county)&d.date_local.str.startswith('2024')].copy()
 print('\ncounty',county,'rows',len(x),'dates',x.date_local.nunique(),'sites',x.site_num.nunique(),'pocs',x.poc.nunique(),'units',x.units.value_counts().to_dict(),'obs count',x.observation_count.value_counts().to_dict())
 print(x.groupby(['site_num','poc']).agg(n=('pm25_daily_mean','size'),days=('date_local','nunique'),lat=('latitude','first'),lon=('longitude','first'),mean=('pm25_daily_mean','mean'),med=('pm25_daily_mean','median')).to_string())
