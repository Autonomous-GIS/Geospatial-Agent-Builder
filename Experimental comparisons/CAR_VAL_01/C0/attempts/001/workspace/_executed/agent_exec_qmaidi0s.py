import json, os, numpy as np, rasterio, pyproj
from rasterio.features import geometry_mask
from rasterio.windows import from_bounds
from shapely.geometry import shape, mapping
from shapely.ops import transform
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
d=json.load(open(base/'counties.geojson'))
f=next(f for f in d['features'] if f['properties'].get('GEOID')=='53033')
g=shape(f['geometry'])
# Assume input geojson WGS84 per standard, transform into raster CRS
with rasterio.open(base/'landcover_wa.tif') as ds:
 trans=pyproj.Transformer.from_crs('EPSG:4326',ds.crs,always_xy=True).transform
 gp=transform(trans,g)
 print('bounds',gp.bounds,'raster bounds',ds.bounds)
 print('projected area km2',gp.area/1e6, 'sqmi',gp.area/2589988.110336)
 # crop
 win=from_bounds(*gp.bounds,transform=ds.transform).round_offsets().round_lengths()
 print('win',win)
 arr=ds.read(1,window=win)
 tr=ds.window_transform(win)
 m=geometry_mask([mapping(gp)],out_shape=arr.shape,transform=tr,invert=True,all_touched=False)
 vals,cts=np.unique(arr[m],return_counts=True)
 print('counts',list(zip(vals.tolist(),cts.tolist())), 'pix total',m.sum(), 'zero',int(np.sum(arr[m]==0)))
 print('covered area',m.sum()*900/1e6,'km2',m.sum()*900/2589988.110336,'sqmi')
 print('nonzero area',np.sum(arr[m]!=0)*900/1e6)
 # all_touched
 mt=geometry_mask([mapping(gp)],out_shape=arr.shape,transform=tr,invert=True,all_touched=True)
 print('all touch total',mt.sum(),'difference')
