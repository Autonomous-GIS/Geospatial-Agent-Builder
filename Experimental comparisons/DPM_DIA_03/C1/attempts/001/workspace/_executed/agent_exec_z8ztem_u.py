import json, os
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson'
d=json.load(open(p)); print(d.keys(),len(d.get('features',[])))
for f in d['features']:
 props=f.get('properties',{})
 if 'Centre' in str(props) or 'Centre' in str(f):
  print('props',props,'geomtype',f['geometry']['type'],'coords nesting',len(f['geometry']['coordinates']))
