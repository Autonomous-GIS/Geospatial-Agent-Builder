import os,json,pandas as pd
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(root/'hospitals.csv')
print(d[(d.state=='TX')&(d.county.str.upper()=='TRAVIS')].to_string(index=False))
g=json.load(open(root/'counties.geojson')); print(g.get('crs'))
for f in g['features']:
 if f['properties']['GEOID']=='48453':
  print(f['properties']); print(f['geometry']['type'], f['geometry']['coordinates'][0][:3]); break
print('Travis prop matches',[(x['properties']['GEOID'],x['properties']['NAME']) for x in g['features'] if x['properties']['NAME'].lower()=='travis'])