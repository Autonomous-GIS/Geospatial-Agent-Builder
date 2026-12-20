import rasterio, os, json
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
for f in D.iterdir():
 print(f.name, f.stat().st_size)
 if f.suffix=='.tif':
  with rasterio.open(f) as ds:
   print(ds.crs,ds.width,ds.height,ds.count,ds.dtypes,ds.nodata,ds.res,ds.bounds, ds.tags(),ds.tags(1))
