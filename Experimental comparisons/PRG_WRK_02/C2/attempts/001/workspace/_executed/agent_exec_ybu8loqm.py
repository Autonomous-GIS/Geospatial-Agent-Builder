import os,pathlib,json,collections
from shapely.geometry import shape
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
g=json.load(open(root/'counties.geojson'))
for f in g['features']:
 if f['properties'].get('NAME')=='Travis' and f['properties'].get('STATEFP')=='48':
  print(f['properties'],shape(f['geometry']).bounds,shape(f['geometry']).area)
