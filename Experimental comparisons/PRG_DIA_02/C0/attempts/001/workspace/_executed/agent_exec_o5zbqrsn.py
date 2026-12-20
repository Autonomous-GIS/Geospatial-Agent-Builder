import os,json, numpy as np, rasterio
from rasterio.mask import mask
from shapely.geometry import shape, box
from shapely.ops import transform
from pyproj import CRS, Transformer
D=os.environ['AGENT_DATA_DIR']; gj=json.load(open(D+'/counties.geojson'))
f=next(f for f in gj['features'] if f['properties'].get('GEOID')=='53033')
g=shape(f['geometry']); print(g.is_valid,g.bounds,g.area,g.centroid.x,g.centroid.y)
with rasterio.open(D+'/elevation_wa.tif') as ds:
 print('geom overlap', g.intersection(box(*ds.bounds)).area/g.area)
 a, tr=mask(ds,[g],crop=True,filled=False,all_touched=False)
 z=a[0].compressed(); print(a.shape,len(z),np.percentile(z,[0,1,5,25,50,75,95,99,100]),z.mean(),z.std(),np.unique(a.mask,return_counts=True))