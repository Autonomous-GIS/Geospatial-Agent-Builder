import pandas as pd, os
from pathlib import Path
d=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv')
d['year']=pd.to_datetime(d.date_local).dt.year
for s in [42,53]:
 x=d[d.state_fips==s]
 print('\nSTATE',s,'rows',len(x))
 print('years',x.groupby('year').agg(rows=('date_local','size'),sites=('site_num','nunique'), county=('county_fips','nunique'),mean=('pm25_daily_mean','mean'),med=('pm25_daily_mean','median')))
 print('duration rows',x.sample_duration.value_counts().to_dict())
 print('units',x.units.unique())
 print('site key duplicates',x.duplicated(['state_fips','county_fips','site_num','poc','date_local']).sum())
 print('year sites',x.groupby('year').apply(lambda z:z[['county_fips','site_num','poc']].drop_duplicates().shape[0]).to_dict())
