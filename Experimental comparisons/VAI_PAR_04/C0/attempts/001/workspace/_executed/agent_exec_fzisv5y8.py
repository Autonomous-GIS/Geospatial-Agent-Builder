import json,os
from shapely.geometry import shape
x=json.load(open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')))
f=next(f for f in x['features'] if f['properties'].get('GEOID')=='04005')
print(f['geometry']['coordinates'][0][0][:3]); print(shape(f['geometry']).bounds, x.get('crs'))