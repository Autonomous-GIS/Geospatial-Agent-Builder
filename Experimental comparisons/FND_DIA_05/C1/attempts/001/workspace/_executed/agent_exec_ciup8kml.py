import pandas as pd, os
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'
df=pd.read_csv(p,parse_dates=['date_local'])
print(df.shape, df.dtypes.to_dict())
print('dates',df.date_local.min(),df.date_local.max(),'state codes',df.state_fips.nunique())
wa=df[(df.state_fips==53)&(df.date_local.dt.year==2024)]
print('wa rows',len(wa),'counties',wa.county_fips.nunique(),'sites',wa[['county_fips','site_num']].drop_duplicates().shape[0], 'pocs',wa.poc.nunique())
print('units',wa.units.value_counts().head().to_dict(),'duration',wa.sample_duration.value_counts().to_dict())
print('county list')
print(wa.groupby('county_fips').agg(rows=('pm25_daily_mean','size'), sites=('site_num','nunique'), min_date=('date_local','min'),max_date=('date_local','max')).to_string())
print('dupes same site date',wa.duplicated(['county_fips','site_num','date_local']).sum(),'duplicate full key',wa.duplicated(['county_fips','site_num','poc','date_local']).sum())
print('obs counts',wa.observation_count.value_counts().head().to_dict())