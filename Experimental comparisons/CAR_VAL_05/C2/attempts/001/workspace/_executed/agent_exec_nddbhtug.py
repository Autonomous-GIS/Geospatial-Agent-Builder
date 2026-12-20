import pandas as pd, pathlib, os, json
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'
df=pd.read_csv(p)
df['date_local']=pd.to_datetime(df.date_local,errors='coerce')
print('rows',len(df),'states',df.state_fips.value_counts().sort_index().to_dict(),'dates',df.date_local.min(),df.date_local.max())
print('units',df.units.value_counts(dropna=False).to_dict(),'durations',df.sample_duration.value_counts(dropna=False).to_dict())
print('PA rows',sum(df.state_fips==42))
x=df[df.state_fips==42]
print('PA date range',x.date_local.min(),x.date_local.max(),'rows year24',sum(x.date_local.dt.year==2024))
y=x[x.date_local.dt.year==2024]
print('year PA rows',len(y),'site key count',y[['state_fips','county_fips','site_num']].drop_duplicates().shape[0], 'site nums', y.site_num.nunique(), 'POCs',y.poc.nunique())
print('counties input',len(json.loads((pathlib.Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson').read_text())['features']))
print('county state FIPS', sorted(set(f['properties']['STATEFP'] for f in json.loads((pathlib.Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson').read_text())['features'])))
print('rows missing fields',x.isna().sum().to_dict())
print('2024 missing',y.isna().sum().to_dict())
print('other 2024 state rows',df[df.date_local.dt.year==2024].state_fips.value_counts().to_dict())
