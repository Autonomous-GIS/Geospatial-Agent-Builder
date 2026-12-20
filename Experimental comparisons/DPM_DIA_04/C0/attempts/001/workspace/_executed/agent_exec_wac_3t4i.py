import geopandas as gpd,json,os
from shapely.geometry import shape
from collections import defaultdict
D=os.environ['AGENT_DATA_DIR']; poly=shape(next(x for x in json.load(open(os.path.join(D,'counties.geojson')))['features'] if x['properties']['GEOID']=='42027')['geometry'])
r=gpd.read_file(os.path.join(D,'roads_pa.gpkg'),bbox=poly.bounds); h=r[r.intersects(poly)]
m=defaultdict(list)
for _,row in h.iterrows():m[row.geometry.wkb].append(row)
g=next(v for v in m.values() if len(v)>1)
for row in g: print({k:row[k] for k in ['LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid']})
print('geometry coords',len(g[0].geometry.coords),g[0].geometry.length)