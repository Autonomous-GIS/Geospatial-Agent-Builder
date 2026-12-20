import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); df=pd.read_csv(p)
w=df[(df.state_fips==53)&df.date_local.str.startswith('2024')].copy()
print('rows',len(w),'stations',w.groupby(['county_fips','site_num']).size().groupby(level=0).size().to_dict())
# exact max per county sorted, all ties count
for cf,g in w.groupby('county_fips'):
 m=g.pm25_daily_mean.max()
 mx=g[g.pm25_daily_mean==m]
 print(cf,len(g),g[['site_num','poc']].drop_duplicates().shape[0],m, mx[['date_local','site_num','poc','latitude','longitude','sample_duration','observation_count']].to_dict('records'))
print('geojson crs',__import__('json').load(open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')))['crs'])