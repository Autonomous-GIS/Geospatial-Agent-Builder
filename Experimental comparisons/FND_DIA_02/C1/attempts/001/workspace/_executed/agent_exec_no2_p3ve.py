import json,os
from shapely.geometry import shape
from shapely.ops import transform
from pyproj import Transformer
f=next(f for f in json.load(open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')))['features'] if f['properties'].get('GEOID')=='48453')
g=shape(f['geometry']); gp=transform(Transformer.from_crs(4326,5070,always_xy=True).transform,g)
print('area km2',gp.area/1e6,'county census land area km2',float(f['properties']['CENSUSAREA'])*2.58999,'area diff%',(gp.area/1e6/(float(f['properties']['CENSUSAREA'])*2.58999)-1)*100)
