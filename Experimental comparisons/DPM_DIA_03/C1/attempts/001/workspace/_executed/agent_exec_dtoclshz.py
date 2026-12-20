import rasterio, json, os
from pathlib import Path
from rasterio.warp import transform_geom
from shapely.geometry import shape
D=json.load(open(Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson')); f=next(f for f in D['features'] if f['properties'].get('GEOID')=='42027')
crs=D['crs']['properties']['name']
print(crs)
with rasterio.open(Path(os.environ['AGENT_DATA_DIR'])/'elevation_pa.tif') as ds:
 g=transform_geom(crs,ds.crs,f['geometry'])
 print(shape(g).bounds)
