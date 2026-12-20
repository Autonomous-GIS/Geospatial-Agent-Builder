import json,os
from shapely.geometry import shape
from pyproj import Transformer
p=os.environ['AGENT_DATA_DIR']+'/counties.geojson'; d=json.load(open(p)); print(d.get('crs'))
f=next(x for x in d['features'] if x['properties'].get('GEOID')=='42027'); g=shape(f['geometry']); print(g.bounds,g.area, f['properties'])
t=Transformer.from_crs('EPSG:4269','EPSG:26918',always_xy=True); q=__import__('shapely.ops',fromlist=['transform']).transform(t.transform,g); print(q.bounds,q.area/1e6)
print('bbox check',t.transform(*g.representative_point().coords[0]))