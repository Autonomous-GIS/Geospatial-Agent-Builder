import os,pandas as pd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(p,usecols=['state_fips','county_fips','site_num','poc','latitude','longitude','date_local','pm25_daily_mean','observation_count','sample_duration'])
df['date_local']=pd.to_datetime(df.date_local,errors='coerce')
print('dates',df.date_local.min(),df.date_local.max(), 'rows',len(df))
y=df[(df.date_local.dt.year==2024)&(df.state_fips==53)&(df.county_fips==33)]
print('king rows',len(y),'sites',y[['site_num','poc','latitude','longitude']].drop_duplicates().to_string(index=False))
print('site num unique',y.site_num.nunique(), 'poc-sites',y[['site_num','poc']].drop_duplicates().shape)
print('dates/site',y.groupby(['site_num','latitude','longitude']).agg(n=('date_local','nunique'),min=('date_local','min'),max=('date_local','max'),avg=('pm25_daily_mean','mean')).to_string())
