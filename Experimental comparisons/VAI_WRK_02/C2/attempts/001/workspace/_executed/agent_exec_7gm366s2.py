import os, pathlib, json, importlib.util
from rasterio import open as rio_open
import fiona
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
print('packages', {x:bool(importlib.util.find_spec(x)) for x in ['rasterio','geopandas','shapely','pyproj','numpy']})
for n in ['elevation_az.tif','landcover_az.tif']:
 with rio_open(root/n) as s:
  print('\n',n, 'driver',s.driver,'crs',s.crs,'size',s.width,s.height,'count',s.count,'dtype',s.dtypes,'nodata',s.nodata,'transform',s.transform,'bounds',s.bounds,'res',s.res,'maskflags',s.mask_flag_enums,'descriptions',s.descriptions,'units',s.units,'colorinterp',s.colorinterp,'tags',s.tags())
with fiona.open(root/'counties.geojson') as c:
 print('\nVECTOR', c.crs, c.schema, len(c))
 for feat in c:
  props=feat['properties']
  if 'Coconino' in str(props): print(dict(props),feat['geometry']['type'])
