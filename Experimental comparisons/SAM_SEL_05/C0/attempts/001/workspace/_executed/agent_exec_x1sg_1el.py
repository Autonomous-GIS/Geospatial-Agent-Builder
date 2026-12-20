import pandas as pd,os
x=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'));x['date']=pd.to_datetime(x.date_local);x=x[(x.date.dt.year==2024)&(x.state_fips==53)&(x.county_fips==33)]
print(x.groupby(['site_num','poc','sample_duration']).agg(n=('date','size'),days=('date','nunique'),avg_obs=('observation_count','mean'),mean=('pm25_daily_mean','mean')).to_string())
print(x[x.site_num==57].head(15)[['poc','date_local','sample_duration','pm25_daily_mean','observation_count']].to_string(index=False))