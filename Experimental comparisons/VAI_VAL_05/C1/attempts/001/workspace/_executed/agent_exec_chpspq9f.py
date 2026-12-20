import pandas as pd, os
p=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'),parse_dates=['date_local'])
k=p[(p.state_fips==53)&(p.county_fips==33)&(p.date_local.dt.year==2024)]
print(k.groupby(['site_num','poc','latitude','longitude']).agg(n=('date_local','size'),unique_dates=('date_local','nunique'),first=('date_local','min'),last=('date_local','max'),minval=('pm25_daily_mean','min'),maxval=('pm25_daily_mean','max'),mean=('pm25_daily_mean','mean'),dur=('sample_duration',lambda x:', '.join(sorted(set(x))))).to_string())
print('Physical by site latlon',k.groupby(['site_num','latitude','longitude']).agg(records=('date_local','size'),days=('date_local','nunique')).to_string())
print('daily overlaps physical',k.groupby(['site_num','date_local']).size().value_counts().to_dict())
