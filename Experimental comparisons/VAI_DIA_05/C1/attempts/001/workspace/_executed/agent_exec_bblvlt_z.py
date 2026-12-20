import json, os
from pathlib import Path
j=json.load(open(Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson'))
for ft in j['features']:
 p=ft['properties']
 if p.get('GEOID') in ['12011','12086']: print(p, ft['geometry']['type'])
import importlib.util
print('geo',importlib.util.find_spec('geopandas'), importlib.util.find_spec('shapely'))