import json, os
from shapely.geometry import shape
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
d=json.load(open(p))
for f in d['features']:
 if f['properties'].get('GEOID') in ['42027','42003']:
  print(f['properties']['GEOID'],f['properties']['NAME'],f['geometry']['type'],len(json.dumps(f['geometry'])))