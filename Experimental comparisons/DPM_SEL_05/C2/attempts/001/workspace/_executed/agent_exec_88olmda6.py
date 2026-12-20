import geopandas as gpd, pandas as pd, json, os
from pathlib import Path
geo=json.load(open(Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson'))
print('crs metadata',geo.get('crs'))
print('PA subset properties',[(f['properties']['GEOID'],f['properties']['NAME']) for f in geo['features'] if f['properties'].get('STATEFP')=='42'][:5])
# date/key duplicates and durations, values
pa=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv',dtype={'state_fips':str,'county_fips':str,'site_num':str,'poc':str})
pa=pa[(pa.state_fips=='42') & pa.date_local.str.startswith('2024')]
key=['state_fips','county_fips','site_num','poc','date_local']
print('duplicate group size distribution',pa.groupby(key).size().value_counts().head(10).to_dict())
d=pa[pa.duplicated(key,keep=False)].sort_values(key)
print(d.head(12).to_string(index=False))
print('duration by site monitor')
print(pa.groupby(['county_fips','site_num','poc']).sample_duration.nunique().value_counts().to_dict())
print(pa.groupby('sample_duration').observation_count.describe().to_string())
