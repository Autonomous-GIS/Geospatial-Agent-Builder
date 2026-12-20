import pandas as pd, json, os
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
f=base/'pm25_daily.csv'
df=pd.read_csv(f)
print('shape',df.shape)
print('dates',df.date_local.min(),df.date_local.max())
print('states',df.state_fips.nunique(),sorted(df.state_fips.unique())[:], 'state4 rows',len(df[df.state_fips==53]))
print('durations',df.sample_duration.value_counts(dropna=False).to_dict())
print('units',df.units.value_counts(dropna=False).to_dict())
print('nans',df.isna().sum().to_dict())
print('dupe key count',df.duplicated(['state_fips','county_fips','site_num','poc','date_local']).sum())
print('WA years rows',len(df[(df.state_fips==53)&df.date_local.str.startswith('2024')]))
print('geo names WA')
g=json.loads((base/'counties.geojson').read_text())
print(g.get('crs'))
print([(x['properties']['GEOID'],x['properties']['NAME']) for x in g['features'] if x['properties'].get('STATEFP')=='53'])
