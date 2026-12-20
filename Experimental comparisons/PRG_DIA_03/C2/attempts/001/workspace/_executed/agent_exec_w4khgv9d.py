import json, os
from pathlib import Path
f=json.load(open(Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson'))
print(f.get('crs'))
for x in f['features']:
 if x['properties']['GEOID']=='42027':
  geom=x['geometry']; print(geom['type'],len(geom['coordinates']),str(geom['coordinates'][0][0][:3]) if geom['type']=='MultiPolygon' else geom['coordinates'][0][:3]); break
