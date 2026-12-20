import json,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
g=json.load(open(p)); fs=[f for f in g['features'] if f['properties'].get('GEOID')=='42003']
print(len(fs),fs[0]['properties'] if fs else None)
try:
 from shapely.geometry import shape,Point
 print('shapely installed',shape(fs[0]['geometry']).geom_type)
except Exception as e: print(type(e).__name__,str(e))