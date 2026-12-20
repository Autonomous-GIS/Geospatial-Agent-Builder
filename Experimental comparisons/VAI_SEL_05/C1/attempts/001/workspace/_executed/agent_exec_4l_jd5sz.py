import json,os
from pathlib import Path
features=json.loads((Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson').read_text())['features']
for f in features:
 if f['properties']['GEOID'] in ['48201','48453']:
  print(f['properties']['GEOID'],f['properties']['NAME'])
