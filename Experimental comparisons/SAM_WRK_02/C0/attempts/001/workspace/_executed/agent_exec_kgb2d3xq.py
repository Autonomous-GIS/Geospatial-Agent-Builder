import json,os
from pathlib import Path
from shapely.geometry import shape
root=Path(os.environ['AGENT_DATA_DIR'])
d=json.load(open(root/'counties.geojson'))
for f in d['features']:
 if f['properties'].get('GEOID')=='53033':
  g=shape(f['geometry']); print(g.bounds, g.is_valid, g.geom_type)
