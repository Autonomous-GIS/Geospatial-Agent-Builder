import geopandas as gpd,json,os
from shapely.geometry import shape
from collections import defaultdict
D=os.environ['AGENT_DATA_DIR']; poly=shape(next(x for x in json.load(open(os.path.join(D,'counties.geojson')))['features'] if x['properties']['GEOID']=='42027')['geometry']);r=gpd.read_file(os.path.join(D,'roads_pa.gpkg'),bbox=poly.bounds);h=r[r.intersects(poly)]
m=defaultdict(list)
for _,x in h.iterrows():m[x.geometry.wkb].append(x)
g=[v for v in m.values() if len(v)>1]
for col in ['FULLNAME','RTTYP','MTFCC','county_geoid']:
 print(col,'varying groups',sum(len(set(str(x[col]) for x in v))>1 for v in g),'of',len(g))
print('group size dist', {n:sum(len(v)==n for v in g) for n in set(map(len,g))})