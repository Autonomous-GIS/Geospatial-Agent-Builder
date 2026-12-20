from pathlib import Path
import rasterio, json, os
root=Path(os.environ['AGENT_DATA_DIR'])
for name in ['elevation_pa.tif','landcover_pa.tif']:
 p=root/name
 with rasterio.open(p) as ds:
  print('\n',name)
  print('driver',ds.driver,'crs',ds.crs,'shape',ds.width,ds.height,'count',ds.count)
  print('transform',ds.transform,'bounds',ds.bounds,'res',ds.res)
  print('dtypes',ds.dtypes,'nodata',ds.nodata,'scales',ds.scales,'offsets',ds.offsets)
  print('descriptions',ds.descriptions,'colorinterp',ds.colorinterp)
  print('mask flags',ds.mask_flag_enums)
  print('tags',ds.tags())
  print('band tags',ds.tags(1))
