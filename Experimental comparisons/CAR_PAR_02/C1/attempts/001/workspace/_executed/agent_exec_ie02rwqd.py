import pandas as pd, os, json
base=os.environ['AGENT_DATA_DIR']
df=pd.read_csv(os.path.join(base,'pm25_daily.csv'))
df['date_local']=pd.to_datetime(df.date_local,errors='coerce')
print('rows',len(df),'states',df.state_fips.value_counts().head(12).to_dict())
x=df[(df.state_fips==53)&(df.date_local.dt.year==2024)]
print('WA2024 rows',len(x),'sites',x[['county_fips','site_num','poc']].drop_duplicates().shape[0])
print('units',x.units.value_counts(dropna=False).to_dict(),'duration',x.sample_duration.value_counts(dropna=False).to_dict())
print('value summary',x.pm25_daily_mean.describe().to_dict(),'missing',x.pm25_daily_mean.isna().sum())
print('coords',x[['latitude','longitude']].drop_duplicates().shape[0],x.latitude.min(),x.latitude.max(),x.longitude.min(),x.longitude.max())
print('counts dates',x.date_local.min(),x.date_local.max())
print('county sites',x.groupby('county_fips').size().to_dict())
with open(os.path.join(base,'counties.geojson')) as f: gj=json.load(f)
print('geojson keys',gj.keys(),'features',len(gj['features']),'props',gj['features'][0]['properties'])