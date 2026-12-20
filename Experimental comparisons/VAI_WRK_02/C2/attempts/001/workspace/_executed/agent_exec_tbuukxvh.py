import os, rasterio, fiona, numpy as np
from shapely.geometry import shape
from shapely.ops import transform as shp_transform
from pyproj import Transformer, Geod
from rasterio.transform import Affine
root=os.environ['AGENT_DATA_DIR']
with fiona.open(root+'/counties.geojson') as fc:
 feat=next(f for f in fc if f['properties'].get('GEOID')=='04005')
 geom=shape(feat['geometry'])
 print('geom valid',geom.is_valid,'type',geom.geom_type,'bounds4326',geom.bounds,'area_deg2',geom.area)
 proj=Transformer.from_crs(fc.crs, 'EPSG:5070',always_xy=True)
 pg=shp_transform(proj.transform,geom)
 print('projected bounds',pg.bounds,'area m2',pg.area,'km2',pg.area/1e6)
with rasterio.open(root+'/landcover_az.tif') as s:
 print('landcover block',s.block_shapes, 'mask counts sample?')
with rasterio.open(root+'/elevation_az.tif') as s:
 print('elevation blocks',s.block_shapes)
