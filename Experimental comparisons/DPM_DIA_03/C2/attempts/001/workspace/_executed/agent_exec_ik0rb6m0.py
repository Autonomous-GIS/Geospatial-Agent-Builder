import os, json, math
from pathlib import Path
import rasterio, numpy as np
from rasterio.warp import transform_bounds
from shapely.geometry import shape, mapping
from shapely.ops import transform as shp_transform
from pyproj import Transformer
from rasterio.windows import from_bounds, Window
from rasterio.features import geometry_mask
root=Path(os.environ['AGENT_DATA_DIR'])
d=json.load(open(root/'counties.geojson')); ft=next(f for f in d['features'] if f['properties'].get('GEOID')=='42027')
g=shape(ft['geometry'])
print('county geometry bounds',g.bounds,'area',g.area)
for nm in ['elevation_pa.tif','landcover_pa.tif']:
 with rasterio.open(root/nm) as s:
  print(nm,'in county CRS bounds', transform_bounds('OGC:CRS84',s.crs,*g.bounds,densify_pts=21))
  geom=shp_transform(Transformer.from_crs('OGC:CRS84',s.crs,always_xy=True).transform,g)
  print('geometry projected bounds',geom.bounds)
  win=from_bounds(*geom.bounds, transform=s.transform).round_offsets().round_lengths()
  win=Window(max(0,win.col_off),max(0,win.row_off),0,0) if False else win
  print('window',win)
  r0=max(0,int(win.row_off)); c0=max(0,int(win.col_off)); r1=min(s.height,int(win.row_off+win.height)); c1=min(s.width,int(win.col_off+win.width))
  if r1>r0 and c1>c0:
   w=Window(c0,r0,c1-c0,r1-r0); arr=s.read(1,window=w); valid=s.read_masks(1,window=w)>0
   inside=geometry_mask([mapping(geom)],out_shape=arr.shape,transform=s.window_transform(w),invert=True)
   vals=arr[inside & valid]
   print('county source pixel stats',arr.shape,'county centers',inside.sum(),'valid in county',len(vals),'range',float(vals.min()) if len(vals) else None,float(vals.max()) if len(vals) else None,'quantiles',np.percentile(vals,[1,50,99]).tolist() if len(vals) else None)
   if nm.startswith('land'):
    u,c=np.unique(vals,return_counts=True);print('hist',dict(zip(u.tolist(),c.tolist())))
