import os,pandas as pd
from pathlib import Path
df=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv')
x=df[(df.state_fips==53)&(df.county_fips==33)&df.date_local.str.startswith('2024')]
print(x.groupby(['site_num','poc','sample_duration']).agg(n=('pm25_daily_mean','size'),start=('date_local','min'),end=('date_local','max'),mean=('pm25_daily_mean','mean'),median=('pm25_daily_mean','median'),min=('pm25_daily_mean','min'),max=('pm25_daily_mean','max')).to_string())
print('\nunique rows duplicates by date/site across pocs')
for s in [57,80]:
 y=x[x.site_num==s].pivot_table(index='date_local',columns='poc',values='pm25_daily_mean',aggfunc='count')
 print(s, y.notna().sum().to_dict(), 'same date overlap', y.dropna().shape[0])
