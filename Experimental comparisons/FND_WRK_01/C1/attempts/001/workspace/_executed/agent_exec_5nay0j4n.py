import os,pandas as pd,json
D=os.environ['AGENT_DATA_DIR']; df=pd.read_csv(os.path.join(D,'pm25_daily.csv'),dtype={'state_fips':str,'county_fips':str,'site_num':str,'poc':str})
df['date']=pd.to_datetime(df.date_local)
w=df[(df.state_fips=='53') & df.date.dt.year.eq(2024)].copy()
print('duration counts',w.sample_duration.value_counts().to_dict())
print(w.groupby('sample_duration').pm25_daily_mean.agg(['count','max','mean']).to_string())
print('county values')
mx=w.loc[w.groupby('county_fips').pm25_daily_mean.idxmax()].sort_values('pm25_daily_mean',ascending=False)
print(mx[['county_fips','date_local','site_num','poc','pm25_daily_mean','observation_count','sample_duration','latitude','longitude']].to_string(index=False))
with open(os.path.join(D,'counties.geojson')) as f: fc=json.load(f)
for ft in fc['features']:
 if ft['properties']['STATEFP']=='53': print(ft['properties'])