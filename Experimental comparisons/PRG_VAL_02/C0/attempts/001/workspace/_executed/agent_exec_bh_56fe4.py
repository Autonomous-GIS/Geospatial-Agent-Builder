from pathlib import Path
import os, json
root=Path(os.environ['AGENT_DATA_DIR'])
print((root/'counties.geojson').read_text()[:600])
try:
 import rasterio
 print('rasterio',rasterio.__version__)
 with rasterio.open(root/'landcover_fl.tif') as ds:
  print(ds.profile)
  print('bounds',ds.bounds,'crs',ds.crs,'nodata',ds.nodata,'shape',ds.shape)
  print('tags',ds.tags())
  print('band tags',ds.tags(1))
except Exception as e: print(type(e),e)
