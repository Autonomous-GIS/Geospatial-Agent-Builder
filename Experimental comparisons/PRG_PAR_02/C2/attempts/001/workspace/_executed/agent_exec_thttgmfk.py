import json, pathlib, os, rasterio, numpy as np
from rasterio.warp import transform_bounds
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
gj=json.load(open(root/'counties.geojson')); print('declared crs',gj.get('crs'))
f=next(f for f in gj['features'] if f['properties'].get('NAME')=='Centre')
print('county bounds', __import__('shapely.geometry').geometry.shape(f['geometry']).bounds)
for fn in ['elevation_pa.tif','landcover_pa.tif']:
 with rasterio.open(root/fn) as d:
  a=d.read(1,masked=True,out_shape=(min(d.height,3000),min(d.width,3000)))
  print(fn,'sampled shape',a.shape,'mask fraction',np.ma.getmaskarray(a).mean(),'valid min max',a.min(),a.max(),'unique sample',np.unique(a.compressed())[:30])
  print('epsg5070 projected bounds',transform_bounds(d.crs,'EPSG:5070',*d.bounds,densify_pts=21))
