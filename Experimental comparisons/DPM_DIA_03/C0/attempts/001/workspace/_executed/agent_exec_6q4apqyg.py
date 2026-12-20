import rasterio, os
from rasterio.warp import transform_bounds
root=os.environ['AGENT_DATA_DIR']
for name in ['elevation_pa.tif','landcover_pa.tif']:
 p=os.path.join(root,name)
 with rasterio.open(p) as d:
  print(name, 'driver',d.driver,'crs',d.crs,'width height',d.width,d.height,'count',d.count,'dtype',d.dtypes,'nodata',d.nodata)
  print('transform',d.transform,'bounds',d.bounds,'res',d.res,'block',d.block_shapes)
  print('units',d.units,'descriptions',d.descriptions,'scales',d.scales,'offsets',d.offsets)
  print('tags',d.tags())
