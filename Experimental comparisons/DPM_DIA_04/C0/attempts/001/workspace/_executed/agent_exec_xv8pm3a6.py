import geopandas as gpd,json,os
from shapely.geometry import shape
D=os.environ['AGENT_DATA_DIR']; poly=shape(next(x for x in json.load(open(os.path.join(D,'counties.geojson')))['features'] if x['properties']['GEOID']=='42027')['geometry'])
r=gpd.read_file(os.path.join(D,'roads_pa.gpkg'),bbox=poly.bounds); h=r[r.intersects(poly)]
# Exact source geometry duplicates (independent of id)
from collections import defaultdict
m=defaultdict(list)
for idx,row in h.iterrows(): m[row.geometry.wkb].append(row.LINEARID)
g=[v for v in m.values() if len(v)>1]
print('exact duplicate geometries groups',len(g),'records',sum(map(len,g)),'same linear IDs?',sum(len(set(v))==1 for v in g))
print('duplicates examples',g[:5])