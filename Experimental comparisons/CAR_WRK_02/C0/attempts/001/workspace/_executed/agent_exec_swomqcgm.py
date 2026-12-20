import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p); d['year']=pd.to_datetime(d.date_local).dt.year
f=d[(d.state_fips==12)&d.year.isin([2023,2024])]
print(f.sort_values('pm25_daily_mean',ascending=False).head(12)[['county_fips','site_num','poc','date_local','pm25_daily_mean','sample_duration']].to_string(index=False))
print(f.groupby('sample_duration').pm25_daily_mean.agg(['count','mean','max']).to_string())
print('geo state features',sum(1 for x in json.load(open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')))['features'] if x['properties']['STATEFP']=='12'))