import json, os
from collections import Counter
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
g=json.load(open(p))
wa=[f['properties'] for f in g['features'] if f['properties'].get('STATEFP')=='53']
print(len(wa),[(x['GEOID'],x['NAME']) for x in wa])
try:
 import geopandas as gpd
 print('geopandas',gpd.__version__)
except Exception as e: print('gpd err',e)
