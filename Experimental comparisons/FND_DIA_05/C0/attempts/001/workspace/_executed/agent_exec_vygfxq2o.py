import pandas as pd,os
x=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'))
w=x[(x.state_fips==53)&(x.date_local.str.startswith('2024'))]
print(w.groupby(['county_fips','sample_duration']).agg(n=('pm25_daily_mean','size'),site=('site_num','nunique'),dates=('date_local','nunique'),max=('pm25_daily_mean','max'),mean=('pm25_daily_mean','mean')).to_string())
print(w.groupby(['county_fips','sample_duration']).size().unstack(fill_value=0).to_string())
print(w[w.county_fips==77].sort_values('pm25_daily_mean',ascending=False).head(10).to_string(index=False))