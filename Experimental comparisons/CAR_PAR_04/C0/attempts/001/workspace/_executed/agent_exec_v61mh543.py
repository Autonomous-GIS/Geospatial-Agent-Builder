import json,os
from shapely.geometry import shape
f=next(f for f in json.load(open(os.environ['AGENT_DATA_DIR']+'/counties.geojson'))['features'] if f['properties']['GEOID']=='04019'); g=shape(f['geometry']); print(g.bounds)
