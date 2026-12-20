import geopandas as gpd, json, os
from shapely.geometry import shape
D=os.environ['AGENT_DATA_DIR']; c=json.load(open(os.path.join(D,'counties.geojson')))
f=next(x for x in c['features'] if x['properties']['GEOID']=='42027'); geom=shape(f['geometry'])
print(geom.bounds,geom.geom_type)
roads=gpd.read_file(os.path.join(D,'roads_pa.gpkg'),layer='roads',bbox=geom.bounds)
print(len(roads),roads.columns,roads.crs)
hit=roads[roads.intersects(geom)].copy()
print('intersect',len(hit),'geoid count',hit.county_geoid.value_counts().to_dict())
print(hit.head(3).to_string())