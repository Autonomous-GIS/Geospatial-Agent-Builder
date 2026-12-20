import os,pandas as pd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(p)
df['date_local']=pd.to_datetime(df.date_local)
print('rows',len(df),'dates',df.date_local.min(),df.date_local.max(),'states',df.state_fips.value_counts().head(15).to_dict())
x=df[(df.state_fips==53)&(df.date_local.dt.year==2024)]
print('WA rows',len(x),'sites distinct keys',x[['county_fips','site_num','poc','latitude','longitude']].drop_duplicates().shape[0])
print(x[['date_local','pm25_daily_mean','units','sample_duration']].describe(include='all').to_string())
print('unit',x.units.value_counts().to_dict(),'duration',x.sample_duration.value_counts().to_dict())
print('sites')
print(x.groupby(['county_fips','site_num','poc','latitude','longitude']).agg(n=('pm25_daily_mean','count'),mean=('pm25_daily_mean','mean')).to_string())
try:
 import geopandas as gpd; print('geopandas',gpd.__version__)
except Exception as e: print('geopandas err',e)
