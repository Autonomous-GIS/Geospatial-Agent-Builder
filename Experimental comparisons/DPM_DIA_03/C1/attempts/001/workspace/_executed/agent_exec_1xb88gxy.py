import os, json, collections, math
from pathlib import Path
import rasterio, numpy as np
from rasterio.warp import transform_bounds, transform_geom
from rasterio.features import geometry_mask
from rasterio.windows import from_bounds
from shapely.geometry import shape, mapping
from shapely.ops import transform as shp_transform
from pyproj import Transformer
root=Path(os.environ['AGENT_DATA_DIR'])
d=json.load(open(root/'counties.geojson')); print('geojson crs',d.get('crs'))
f=next(f for f in d['features'] if f['properties'].get('NAME')=='Centre' and f['properties'].get('STATEFP')=='42')
g=shape(f['geometry']); print('county geographic bounds',g.bounds,'area deg',g.area, 'area sq mi reported',f['properties']['CENSUSAREA'])
# use crs declared likely EPSG:4269?
print('geojson crs obj',d.get('crs'))
for name in ['elevation_pa.tif','landcover_pa.tif']:
 with rasterio.open(root/name) as ds:
  print(name,'county bounds in crs',transform_bounds('EPSG:4269',ds.crs,*g.bounds,densify_pts=41))
  geom=transform_geom('EPSG:4269',ds.crs,mapping(g))
  win=from_bounds(*shape(geom).bounds,transform=ds.transform).round_offsets().round_lengths()
  win=win.intersection(rasterio.windows.Window(0,0,ds.width,ds.height))
  print('window',win)
  a=ds.read(1,window=win,masked=True)
  tr=ds.window_transform(win)
  inside=geometry_mask([geom],out_shape=a.shape,transform=tr,invert=True,all_touched=False)
  data=a.data
  valid=~np.ma.getmaskarray(a)&inside
  print('shape',a.shape,'county grid cells',int(inside.sum()),'valid county',int(valid.sum()), 'valid %',valid.sum()/max(inside.sum(),1))
  if name.startswith('elev'):
   print('value range/mean',float(data[valid].min()),float(data[valid].max()),float(data[valid].mean()), 'quantiles',np.quantile(data[valid],[.01,.5,.99]))
  else:
   print('classes',collections.Counter(data[valid].tolist()).most_common())
