import os,json,rasterio,numpy as np
from rasterio.mask import mask
from pyproj import Transformer
from shapely.geometry import shape,mapping
p=os.environ['AGENT_DATA_DIR']; d=json.load(open(p+'/counties.geojson')); t=Transformer.from_crs('OGC:CRS84','EPSG:5070',always_xy=True)
for f in d['features']:
 if f['properties'].get('GEOID') in ('42027','42003'):
  geom=shape(f['geometry']); from shapely.ops import transform
  geom=transform(t.transform,geom)
  with rasterio.open(p+'/landcover_pa.tif') as ds:
   a,tr=mask(ds,[mapping(geom)],crop=True,filled=False)
  x=a[0].compressed(); vals,c=np.unique(x,return_counts=True)
  print(f['properties']['NAME'],a.shape,len(x),list(zip(vals.tolist(),c.tolist())))