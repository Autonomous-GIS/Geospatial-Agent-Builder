import os,pandas as pd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(p,parse_dates=['date_local'])
print(df.shape,df.date_local.min(),df.date_local.max())
print(df.units.value_counts().head(10).to_dict())
d=df[(df.date_local.dt.year==2024)&(df.state_fips==42)]
print('PA 2024 records',len(d),'sites',d.groupby(['state_fips','county_fips','site_num']).ngroups,'POCs',d.poc.nunique(),'dates',d.date_local.min(),d.date_local.max())
s=d.groupby(['state_fips','county_fips','site_num']).agg(lat=('latitude','median'),lon=('longitude','median'),n=('pm25_daily_mean','count'),pocs=('poc','nunique'), counties=('county_fips','nunique')).reset_index()
print(s.to_string(index=False))
print('PA counties in tracts with pop?')