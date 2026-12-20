import pandas as pd, os, json
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'
df=pd.read_csv(p, usecols=['state_fips','county_fips','site_num','poc','latitude','longitude','date_local','pm25_daily_mean','units','observation_count','sample_duration'])
x=df[(df.state_fips==53)&(df.county_fips==33)].copy()
print('all rows',len(df),'WA King',len(x))
print(x.head(12).to_string(index=False)); print('date ranges',x.date_local.min(),x.date_local.max())
print('sites/pocs',x.groupby(['site_num','latitude','longitude']).poc.nunique().to_string())
print('unit/duration',x.units.value_counts().to_dict(),x.sample_duration.value_counts().to_dict())
print('site summary rows/years')
x['year']=pd.to_datetime(x.date_local).dt.year
print(x.groupby(['site_num','year']).agg(rows=('date_local','size'),dates=('date_local','nunique'),pocs=('poc','nunique'), min=('date_local','min'), max=('date_local','max')).to_string())
print('duplicate date/site records',x.duplicated(['site_num','date_local']).sum(), 'dup site,poc,date', x.duplicated(['site_num','poc','date_local']).sum())
