import pandas as pd,os
x=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')); x['date_local']=pd.to_datetime(x.date_local); x=x[(x.state_fips==12)&x.county_fips.isin([11,86])&(x.date_local.dt.year==2024)]
print(x.groupby(['county_fips','sample_duration']).agg(rows=('pm25_daily_mean','size'), sites=('site_num','nunique'),mean=('pm25_daily_mean','mean'),sd=('pm25_daily_mean','std'),obs=('observation_count','median')).to_string())
# dupes per site/poc/date/dur
print('key duplicate count',x.duplicated(['county_fips','site_num','poc','date_local','sample_duration']).sum())
print(x.groupby(['county_fips','sample_duration']).date_local.nunique())
# date overlaps at sites per duration
print(x.groupby(['county_fips','site_num','date_local']).size().value_counts().sort_index())
