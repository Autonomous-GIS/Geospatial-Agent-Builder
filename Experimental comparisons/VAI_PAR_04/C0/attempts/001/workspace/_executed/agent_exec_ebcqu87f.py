import rasterio, numpy as np, os, json
from rasterio.mask import mask
from rasterio.features import geometry_mask
from shapely.geometry import shape
from collections import Counter
p=os.path.join(os.environ['AGENT_DATA_DIR'],'landcover_az.tif')
gj=json.load(open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')))
f=next(f for f in gj['features'] if f['properties'].get('GEOID')=='04005')
geom=shape(f['geometry'])
with rasterio.open(p) as ds:
 from rasterio.warp import transform_geom
 g=transform_geom('EPSG:4326' if f.get('crs') is None else ds.crs, ds.crs, f['geometry'])
 # geojson no crs typically coordinates lon lat
 arr, tr=mask(ds,[g],crop=True,filled=True)
 a=arr[0]
 print('crop shape',a.shape,'counts',Counter(a.ravel()).most_common())
 print('sum pixels',a.size,'nonzero',np.count_nonzero(a))
 print('geom area',geom.area)
