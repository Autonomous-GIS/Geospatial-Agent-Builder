import json, os
from pathlib import Path
from collections import Counter
import rasterio
from rasterio.warp import transform_geom
from rasterio.features import geometry_mask
from rasterio.windows import from_bounds
from shapely.geometry import shape, mapping
from shapely.ops import transform
from pyproj import Transformer
root=Path(os.environ['AGENT_DATA_DIR'])
fc=json.loads((root/'counties.geojson').read_text())
print([(f['properties']['GEOID'],f['properties']['NAME']) for f in fc['features'] if f['properties']['STATEFP']=='12'])
f=next(f for f in fc['features'] if f['properties']['GEOID']=='12086')
with rasterio.open(root/'landcover_fl.tif') as ds:
 tr=Transformer.from_crs('EPSG:4326',ds.crs,always_xy=True)
 geom=transform(tr.transform,shape(f['geometry']))
 win=from_bounds(*geom.bounds,transform=ds.transform).round_offsets().round_lengths()
 win=win.intersection(rasterio.windows.Window(0,0,ds.width,ds.height))
 print('bounds',geom.bounds,'window',win)
 a=ds.read(1,window=win)
 aff=ds.window_transform(win)
 mask=geometry_mask([mapping(geom)],out_shape=a.shape,transform=aff,invert=True,all_touched=False)
 maskat=geometry_mask([mapping(geom)],out_shape=a.shape,transform=aff,invert=True,all_touched=True)
 print('array',a.shape,'pixels center',mask.sum(),'all touched',maskat.sum())
 print('inside classes',Counter(a[mask].ravel()).most_common())
 dev=(a>=21)&(a<=24)
 for name,m in [('center',mask),('all',maskat)]:
  n=int((dev&m).sum()); print(name,'dev',n,n*900/1e6,'outside selected count',int((m&~mask).sum()))
