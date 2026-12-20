import rasterio, os, json
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
for p in base.glob('*.tif'):
 with rasterio.open(p) as ds:
  print('\n',p.name,'driver',ds.driver,'crs',ds.crs,'size',ds.width,ds.height,'count',ds.count,'dtype',ds.dtypes,'nodata',ds.nodata,'transform',ds.transform,'bounds',ds.bounds,'block',ds.block_shapes)
  print('mask flags',ds.mask_flag_enums,'tags',ds.tags())
