import json, os, rasterio, numpy as np
from rasterio.warp import transform_geom
from shapely.geometry import shape
from shapely.ops import transform as shp_transform
from pyproj import Transformer
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
d=json.load(open(p)); feat=next(x for x in d['features'] if x['properties'].get('GEOID')=='04005')
g=shape(feat['geometry']); print(g.is_valid,g.bounds,g.area)
t=Transformer.from_crs('EPSG:4326','EPSG:5070',always_xy=True).transform
gp=shp_transform(t,g); print(gp.is_valid,gp.bounds,gp.area/1e6)
