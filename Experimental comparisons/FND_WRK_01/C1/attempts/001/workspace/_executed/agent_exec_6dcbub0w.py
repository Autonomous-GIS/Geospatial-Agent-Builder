import os,pandas as pd,json,numpy as np
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(p,dtype={'state_fips':str,'county_fips':str,'site_num':str,'poc':str},parse_dates=['date_local'])
print(df.shape,df.dtypes.to_dict())
print('states',df.state_fips.value_counts().head(15).to_dict())
print('date range',df.date_local.min(),df.date_local.max())
print('2024 rows',len(df[(df.date_local.dt.year==2024)]))
print('units',df.units.value_counts(dropna=False).to_dict(),'duration',df.sample_duration.value_counts(dropna=False).to_dict())
w=df[(df.state_fips.str.zfill(2)=='53') & (df.date_local.dt.year==2024)]
print('WA rows',w.shape,'counties',w.county_fips.nunique(),'records counts',w.observation_count.value_counts(dropna=False).head(10).to_dict())
print('sample WA',w.head().to_string(index=False))
print('duplicates station/day',w.duplicated(['state_fips','county_fips','site_num','poc','date_local']).sum())
