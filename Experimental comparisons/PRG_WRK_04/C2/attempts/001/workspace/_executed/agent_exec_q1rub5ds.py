import json,os
from pathlib import Path
v=json.loads((Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson').read_text())
for f in v['features']:
 p=f['properties']
 if p['STATEFP']=='42' and p['NAME'] in ('Centre','Allegheny'):
  print(p['GEOID'],p['NAME'],f['geometry']['type'],len(json.dumps(f['geometry'])))
