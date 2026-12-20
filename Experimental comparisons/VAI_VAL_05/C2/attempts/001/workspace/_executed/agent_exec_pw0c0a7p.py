import os,pandas as pd
D=os.environ['AGENT_DATA_DIR']; d=pd.read_csv(D+'/pm25_daily.csv'); d['date_local']=pd.to_datetime(d.date_local); k=d[(d.state_fips==53)&(d.county_fips==33)&(d.date_local.dt.year==2024)]
print(k.groupby(['sample_duration','site_num','poc']).agg(rows=('date_local','size'),days=('date_local','nunique'),min=('pm25_daily_mean','min'),max=('pm25_daily_mean','max')).to_string())
print('durations global 2024',d[d.date_local.dt.year==2024].sample_duration.value_counts().to_dict())
