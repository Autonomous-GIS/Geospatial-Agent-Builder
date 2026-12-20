import os, pandas as pd, json, numpy as np
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']; df=pd.read_csv(os.path.join(D,'pm25_daily.csv')); df.date_local=pd.to_datetime(df.date_local); df=df[(df.state_fips==53)&(df.county_fips==33)&(df.date_local.dt.year==2024)]
print('records',len(df),'units',df.units.unique(),'durations',df.sample_duration.value_counts().to_dict(),'sites',df.site_num.nunique())
print(df.groupby(['site_num','sample_duration']).agg(rows=('pm25_daily_mean','size'),dates=('date_local','nunique'),mean=('pm25_daily_mean','mean')).to_string())
print('date daily rows per site durations')
print(df.groupby(['site_num','date_local']).size().describe().to_dict())
# calculate alternate duration records means by site, all available daily date means and compare
for label,sub in [('full24_only',df[df.sample_duration.isin(['24 HOUR','24-HR BLK AVG'])]),('24hr_block_only',df[df.sample_duration=='24-HR BLK AVG']),('1h_only',df[df.sample_duration=='1 HOUR'])]:
 sd=sub.groupby(['site_num','date_local']).pm25_daily_mean.mean().groupby('site_num').agg(['mean','count'])
 print(label,sd.to_dict('index'))
print('csv records overview',pd.read_csv(os.path.join(W,'results.csv')).shape)
print(open(os.path.join(W,'analysis.py')).read()[:7000])