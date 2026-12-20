import importlib.util, rasterio
print('scipy',bool(importlib.util.find_spec('scipy')),'matplotlib',bool(importlib.util.find_spec('matplotlib')),'osgeo',bool(importlib.util.find_spec('osgeo')))
from rasterio.warp import transform
from shapely.ops import transform as shp_transform
from pyproj import Transformer
import json, pathlib, os
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); f=next(f for f in json.load(open(root/'counties.geojson'))['features'] if f['properties'].get('GEOID')=='04019')
g=shp_transform(Transformer.from_crs('EPSG:4326','EPSG:26912',always_xy=True).transform,__import__('shapely').geometry.shape(f['geometry']))
print('utm bounds',g.bounds)
