import os,pandas as pd,numpy as np
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
chunks=[]
for c in pd.read_csv(p,chunksize=500000):
 z=c[(c.state_fips==42)&(c.county_fips==3)&(c.date_local.str.startswith('2024'))]
 if len(z):chunks.append(z)
df=pd.concat(chunks,ignore_index=True)
df['date_local']=pd.to_datetime(df.date_local)
print(df.groupby(['site_num','poc']).agg(rows=('date_local','size'),days=('date_local','nunique'),mean=('pm25_daily_mean','mean'),min=('pm25_daily_mean','min'),max=('pm25_daily_mean','max')).to_string())
print('\nsite unique dates and annual summaries:')
print(df.groupby('site_num').agg(rows=('date_local','size'),days=('date_local','nunique'),mean=('pm25_daily_mean','mean'),median=('pm25_daily_mean','median'),sd=('pm25_daily_mean','std'),min=('pm25_daily_mean','min'),max=('pm25_daily_mean','max')).to_string())
print('missing invalid values',df.pm25_daily_mean.isna().sum(), 'units',df.units.unique(), 'dur',df.sample_duration.unique())
print('multiple rows site-date',df.groupby(['site_num','date_local']).size().value_counts().sort_index().to_dict())
