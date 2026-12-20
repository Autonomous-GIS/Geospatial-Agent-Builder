import json, os, pandas as pd
from pathlib import Path
from shapely.geometry import shape, Point
root=Path(os.environ['AGENT_DATA_DIR']); j=json.load(open(root/'counties.geojson'))
for f in j['features']:
 if f['properties'].get('GEOID')=='48453':
  print(f['properties'],j.get('crs')); print(shape(f['geometry']).bounds,shape(f['geometry']).is_valid)
# headers and full rough profile
p=root/'pm25_daily.csv'; d=pd.read_csv(p, usecols=['state_fips','county_fips','site_num','poc','latitude','longitude','date_local'])
print('rows',len(d),'dates',d.date_local.min(),d.date_local.max())
print('fips records selected county identifiers', d[(d.state_fips==48)&(d.county_fips==453)].shape[0])
print(d[(d.state_fips==48)&(d.county_fips==453)].date_local.min(),d[(d.state_fips==48)&(d.county_fips==453)].date_local.max())
