import json, os
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson'
d=json.load(open(p)); print(d.keys(),d.get('crs')); print(len(d['features'])); print(d['features'][0]['properties'])
for f in d['features']:
 props=f['properties']
 if any('Centre' in str(v) for v in props.values()): print(props)
