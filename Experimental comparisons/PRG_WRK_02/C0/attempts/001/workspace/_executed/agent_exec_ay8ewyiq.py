import os,json
from rasterio.warp import transform_geom
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
j=json.load(open(p)); ft=next(x for x in j['features'] if x['properties']['NAME']=='Travis' and x['properties']['STATEFP']=='48'); print(ft['properties']); print(ft['geometry']['type'])
import rasterio, numpy as np
from rasterio.mask import mask
land=os.path.join(os.environ['AGENT_DATA_DIR'],'landcover_tx.tif')
with rasterio.open(land) as ds:
 geom=transform_geom('EPSG:4326','EPSG:5070',ft['geometry'])
 a,tr=mask(ds,[geom],crop=True,filled=False)
 print(a.shape,tr, np.unique(a.compressed(),return_counts=True))