import pandas as pd, os
f=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(f); d=d[d.state_fips==42];d['year']=pd.to_datetime(d.date_local).dt.year
print(pd.crosstab(d.year,d.sample_duration))
print(d.groupby(['sample_duration','observation_count']).size().head(30))
# per monitor years, records, dates by duration
x=d.groupby(['county_fips','site_num','poc','sample_duration','year']).agg(n=('pm25_daily_mean','size'), days=('date_local','nunique'), vals=('pm25_daily_mean','count')).reset_index()
print(x.to_string(index=False)[:6000])