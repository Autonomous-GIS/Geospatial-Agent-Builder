import rasterio, json, os, collections
from pathlib import Path
import fiona
D=Path(os.environ['AGENT_DATA_DIR'])
r=D/'landcover_az.tif'
with rasterio.open(r) as ds:
 print('raster CRS',ds.crs,'bounds',ds.bounds,'size',ds.width,ds.height,'count',ds.count,'dtype',ds.dtypes,'nodata',ds.nodata,'transform',ds.transform)
 print('tags',ds.tags()); print('band tags',ds.tags(1)); print('units',ds.units)
p=D/'counties.geojson'
with fiona.open(p) as src:
 print('county CRS',src.crs,'schema',src.schema,'count',len(src))
 for f in src:
  props=dict(f['properties'])
  if 'Coconino' in str(props): print(props)
