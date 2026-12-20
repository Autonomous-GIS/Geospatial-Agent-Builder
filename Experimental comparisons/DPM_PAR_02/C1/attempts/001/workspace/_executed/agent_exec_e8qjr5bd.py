import os,json,rasterio,numpy as np
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])
paths=[p/'miami_landcover.tif',p/'miami_elevation.tif']
with rasterio.open(paths[0]) as a, rasterio.open(paths[1]) as b:
 print('grid equal',a.crs==b.crs,a.transform==b.transform,a.width==b.width,a.height==b.height)
 for ds in [a,b]:
  x=ds.read(1,masked=True); vals=x.compressed()
  print(ds.name.split('/')[-1],ds.crs,ds.width,ds.height,ds.transform,'nodata',ds.nodata,'valid',vals.size,'masked',int(x.mask.sum()),'range', (float(vals.min()),float(vals.max())) if vals.size else None)
  if ds.count==1 and ds.dtypes[0]=='uint8': print('classes',np.unique(vals).tolist())
  print('tags',ds.tags())
print('files',[(x.name,x.stat().st_size) for x in paths+[p/'grid_metadata.json']])
print('json valid',json.load(open(p/'grid_metadata.json'))['grid'])