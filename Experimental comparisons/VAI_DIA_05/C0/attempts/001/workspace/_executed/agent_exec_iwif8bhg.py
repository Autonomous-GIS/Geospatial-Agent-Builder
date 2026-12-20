import json,os
from shapely.geometry import shape,Point
j=json.load(open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')))
for target in ['12011','12086']:
 ft=next(f for f in j['features'] if f['properties']['GEOID']==target)
 print(target,ft['properties']['NAME'])