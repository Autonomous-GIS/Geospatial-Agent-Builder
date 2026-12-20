import rasterio, os, json
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
for f in base.iterdir():
 print(f.name,f.stat().st_size)
 if f.suffix=='.tif':
  with rasterio.open(f) as ds:
   print(ds.profile, 'bounds',ds.bounds,'nodata',ds.nodata,'crs',ds.crs,'mask flags',ds.mask_flag_enums)
