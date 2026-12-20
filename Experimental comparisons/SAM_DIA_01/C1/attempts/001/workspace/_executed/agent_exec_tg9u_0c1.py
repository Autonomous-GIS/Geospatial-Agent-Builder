import importlib.util
for m in ['pyogrio','shapely','pyproj']:
 print(m, bool(importlib.util.find_spec(m)))
import geopandas as gpd, os, time
D=os.environ['AGENT_DATA_DIR']; co=gpd.read_file(os.path.join(D,'counties.geojson')); county=co[co.GEOID=='42027'].to_crs(4326)
print(county.total_bounds)
t=time.time()
roads=gpd.read_file(os.path.join(D,'roads_pa.gpkg'),bbox=tuple(county.total_bounds))
print('roads bbox loaded',len(roads),time.time()-t,roads.crs, roads.RTTYP.value_counts(dropna=False).to_dict())