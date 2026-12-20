import os, json, numpy as np, rasterio
from pathlib import Path
from rasterio.mask import mask
from rasterio.crs import CRS
from shapely.geometry import shape
from shapely.ops import transform as shp_transform
from pyproj import Transformer
j=json.load(open(Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson'))
crs=CRS.from_user_input(j['crs']['properties']['name'])
with rasterio.open(Path(os.environ['AGENT_DATA_DIR'])/'landcover_pa.tif') as ds:
 f=next(x for x in j['features'] if x['properties']['NAME']=='Centre' and x['properties']['STATEFP']=='42')
 geom=shape(f['geometry'])
 trans=Transformer.from_crs(crs, ds.crs, always_xy=True)
 geom=shp_transform(trans.transform,geom)
 a, aff=mask(ds,[geom.__geo_interface__],crop=True,all_touched=False,filled=False)
 v=a[0].compressed()
 vals,c=np.unique(v,return_counts=True)
 print(a.shape, 'crop pixels',a.size,'valid',len(v), 'nodata', ds.nodata, 'features values',list(zip(vals.tolist(),c.tolist())), 'pixel area',abs(ds.transform.a*ds.transform.e))