import os,json,pathlib,rasterio,numpy as np
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
r=json.load(open(ws/'grid_checks.json'))
print(json.dumps({k:r[k] for k in ['target_grid','validation','limitations']},indent=2))
for n in ['centre_elevation_aligned.tif','centre_landcover_aligned.tif']:
 with rasterio.open(ws/n) as d:
  a=d.read(1,masked=True)
  print(n,d.crs,d.transform,d.width,d.height,d.bounds,d.nodata,d.dtypes,'mask',np.ma.count(a), 'range',a.min(),a.max(),'tags',d.tags())
