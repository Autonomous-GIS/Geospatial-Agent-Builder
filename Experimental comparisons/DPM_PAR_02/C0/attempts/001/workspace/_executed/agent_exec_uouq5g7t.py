import rasterio, json, os
from rasterio.warp import transform_geom
from rasterio.features import geometry_window
from shapely.geometry import shape
from shapely.ops import transform
from pyproj import Transformer
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson'); d=json.load(open(p)); f=next(x for x in d['features'] if x['properties']['NAME']=='Miami-Dade')
g=shape(f['geometry']); print(g.bounds,g.is_valid,g.geom_type)
t=Transformer.from_crs('EPSG:4326','EPSG:5070',always_xy=True); gp=transform(t.transform,g); print(gp.bounds,gp.is_valid)
with rasterio.open(os.path.join(os.environ['AGENT_DATA_DIR'],'landcover_fl.tif')) as ds:
 print('bounds', ds.bounds)
 w=geometry_window(ds,[gp.__geo_interface__]); print(w, w.width,w.height,ds.window_transform(w))
