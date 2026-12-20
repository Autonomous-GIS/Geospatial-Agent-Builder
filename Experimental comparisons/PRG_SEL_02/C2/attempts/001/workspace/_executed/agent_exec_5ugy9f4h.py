import rasterio, numpy as np, fiona, collections, os, json
from pyproj import Transformer
from shapely.geometry import shape
from shapely.ops import transform
p='/tmp/gis_run_6gaj9k3t/input/landcover_az.tif'; v='/tmp/gis_run_6gaj9k3t/input/tracts_az.gpkg'
with rasterio.open(p) as ds:
 hist=collections.Counter()
 for _,w in ds.block_windows(1): hist.update(np.unique(ds.read(1,window=w),return_counts=True)[0].tolist()) if False else None
 # accurate counts
 for _,w in ds.block_windows(1):
  vals,c=np.unique(ds.read(1,window=w),return_counts=True)
  hist.update(dict(zip(vals.tolist(),c.tolist())))
 print('histogram',sorted(hist.items()))
with fiona.open(v,layer='tracts') as src:
 selected=[dict(f) for f in src if f['properties']['STATEFP']=='04' and f['properties']['COUNTYFP']=='013']
 print('Maricopa count',len(selected))
 print('extent geographic', min(shape(f['geometry']).bounds[0] for f in selected),min(shape(f['geometry']).bounds[1] for f in selected),max(shape(f['geometry']).bounds[2] for f in selected),max(shape(f['geometry']).bounds[3] for f in selected))
 print('sample',selected[0]['properties'])
