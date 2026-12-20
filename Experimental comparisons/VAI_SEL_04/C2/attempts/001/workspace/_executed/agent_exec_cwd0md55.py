import os,json,pandas as pd
base=os.environ['AGENT_DATA_DIR']
with open(os.path.join(base,'counties.geojson')) as f: g=json.load(f)
print(g.keys(),len(g['features']))
print(g['features'][0]['properties'])
df=pd.read_csv(os.path.join(base,'pm25_daily.csv'))
print(df.shape); print(df.dtypes); print('year range',df.date_local.min(),df.date_local.max())
print('state/county combos',df.groupby(['state_fips','county_fips']).size().sort_values(ascending=False).head(12))
print('units',df.units.value_counts().head()); print('dur',df.sample_duration.value_counts()); print('obs count',df.observation_count.value_counts().head())
