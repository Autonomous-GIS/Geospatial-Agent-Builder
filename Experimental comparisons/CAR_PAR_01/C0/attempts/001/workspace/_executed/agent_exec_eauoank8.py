import os, json, numpy as np, rasterio
from rasterio.mask import mask
from shapely.geometry import shape
p=os.environ['AGENT_DATA_DIR']+'/counties.geojson'; j=json.load(open(p)); feat=next(f for f in j['features'] if f['properties'].get('GEOID')=='04019'); geom=shape(feat['geometry'])
with rasterio.open(os.environ['AGENT_DATA_DIR']+'/elevation_az.tif') as ds:
 a,t=mask(ds,[feat['geometry']],crop=True,filled=False)
 x=a[0].compressed();print('shape',a.shape,'n',x.size,'range',x.min(),x.max(),'percentiles',np.percentile(x,[1,5,25,50,75,95,99]))
 print('transform',t)
