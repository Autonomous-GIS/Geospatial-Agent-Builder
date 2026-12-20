import os, pathlib, numpy as np, rasterio, json
from rasterio.features import geometry_mask
from rasterio.warp import transform_geom
from collections import Counter
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])
f=json.load(open(p/'counties.geojson')); king=[x for x in f['features'] if x['properties'].get('GEOID')=='53033'][0]
with rasterio.open(p/'landcover_wa.tif') as d:
 geom=transform_geom('OGC:CRS84',d.crs,king['geometry'])
 from rasterio.features import geometry_window
 win=geometry_window(d,[geom])
 a=d.read(1,window=win)
 mask=geometry_mask([geom],out_shape=a.shape,transform=d.window_transform(win),invert=True)
 vals,c=np.unique(a[mask],return_counts=True)
 print('window',win,'king classes',dict(zip(vals.tolist(),c.tolist())))
 print('tags namespaces',d.tag_namespaces())
