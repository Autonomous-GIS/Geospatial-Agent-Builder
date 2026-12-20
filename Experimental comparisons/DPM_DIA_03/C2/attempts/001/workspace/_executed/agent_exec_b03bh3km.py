import rasterio, os, json
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
for name in ['elevation_pa.tif','landcover_pa.tif']:
 p=root/name
 with rasterio.open(p) as ds:
  print('\n',name)
  print('driver',ds.driver,'crs',ds.crs,'size',ds.width,ds.height,'count',ds.count,'dtype',ds.dtypes)
  print('transform',ds.transform,'bounds',ds.bounds,'res',ds.res)
  print('nodata',ds.nodatavals,'scale',ds.scales,'offset',ds.offsets,'units',ds.units)
  print('desc',ds.descriptions,'colorinterp',ds.colorinterp,'maskflags',ds.mask_flag_enums)
  print('tags',ds.tags())
  for i in range(1,ds.count+1): print('band tags',i,ds.tags(i))
