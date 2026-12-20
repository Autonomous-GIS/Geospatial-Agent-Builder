import json, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
d=json.load(open(p)); fs=[x for x in d['features'] if x['properties'].get('GEOID')=='48453']; print(len(fs), fs[0]['properties'] if fs else '')
if fs: print(fs[0]['geometry']['type'], str(fs[0]['geometry'])[:400])
import rasterio
