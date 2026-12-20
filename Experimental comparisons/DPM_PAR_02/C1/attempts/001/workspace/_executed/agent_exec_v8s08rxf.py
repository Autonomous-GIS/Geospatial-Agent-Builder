import rasterio, numpy as np, json, os
from pathlib import Path
from rasterio.windows import from_bounds
from rasterio.warp import transform_bounds
from shapely.geometry import shape
root=Path(os.environ['AGENT_DATA_DIR']); g=json.load(open(root/'counties.geojson'))
f=next(x for x in g['features'] if x['properties']['GEOID']=='12086'); geom=shape(f['geometry'])
b=transform_bounds('EPSG:4326','EPSG:5070',*geom.bounds)
with rasterio.open(root/'landcover_fl.tif') as ds:
 w=from_bounds(*b,transform=ds.transform).round_offsets().round_lengths()
 print('bounds',b,'window',w,'window bounds',rasterio.windows.bounds(w,ds.transform))
 a=ds.read(1,window=w)
 u,c=np.unique(a,return_counts=True); print('lc unique counts',list(zip(u.tolist(),c.tolist())))
with rasterio.open(root/'elevation_fl.tif') as ds:
 w=from_bounds(*geom.bounds,transform=ds.transform)
 a=ds.read(1,window=w)
 print('elev window',w,'data',a.shape,'minmax',float(a.min()),float(a.max()),'valid',int(np.count_nonzero(a!=ds.nodata)))