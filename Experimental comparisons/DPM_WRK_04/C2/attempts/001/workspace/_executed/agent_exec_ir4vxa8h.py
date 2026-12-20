from pathlib import Path
import os,csv,json,rasterio,numpy as np
ws=Path(os.environ['AGENT_WORKSPACE'])
with open(ws/'metadata.csv') as f: m=dict(csv.reader(f))
print(m)
with rasterio.open(ws/'county_landcover.tif') as d:
 print('check',d.crs,d.shape,d.transform,d.bounds,d.nodata,d.compression,d.count,d.dtypes,d.dataset_mask().sum(), 'pixels', d.width*d.height)
print('files',[(x.name,x.stat().st_size) for x in ws.iterdir() if x.is_file() and x.name in ['county_landcover.tif','metadata.csv','analysis.py']])