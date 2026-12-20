import os,pathlib,pandas as pd
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); chunks=[]
for c in pd.read_csv(D/'pm25_daily.csv',chunksize=400000):
 x=c[(c.state_fips==53)&(c.county_fips==33)&c.date_local.str.startswith('2024')]
 if len(x): chunks.append(x)
df=pd.concat(chunks,ignore_index=True)
for dur,g in df.groupby('sample_duration'):
 print('\n',dur, len(g)); print(g.groupby(['site_num','poc']).agg(n=('pm25_daily_mean','size'),days=('date_local','nunique'),mean=('pm25_daily_mean','mean'),sd=('pm25_daily_mean','std')).round(3).to_string())
 print('multi same day/site',g.duplicated(['site_num','date_local']).sum())
