import os, json, numpy as np, pandas as pd, fiona, rasterio
from rasterio.features import rasterize
from rasterio.windows import Window
from shapely.geometry import shape, box
from shapely.ops import transform as shp_transform
from shapely.strtree import STRtree
from pyproj import Transformer
from collections import defaultdict
p=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
# Read tracts and transform to raster CRS
trans=Transformer.from_crs('EPSG:4326','EPSG:5070',always_xy=True).transform
tracts=[]
with fiona.open(p+'/tracts_pa.gpkg',layer='tracts') as src:
 for feat in src:
  props=feat['properties']; g=shp_transform(trans,shape(feat['geometry']))
  tracts.append((str(props['GEOID']),g,props))
# independent county boundaries from geojson, select PA
counties=[]
with fiona.open(p+'/counties.geojson') as src:
 for feat in src:
  props=feat['properties']
  if str(props['STATEFP']).zfill(2)=='42':
   g=shp_transform(trans,shape(feat['geometry']))
   counties.append((str(props['GEOID']).zfill(5),g,props))
print('feature counts',len(tracts),len(counties))

def zonal(polys):
 geoms=[t[1] for t in polys]; tree=STRtree(geoms); counts=np.zeros(len(polys),dtype=np.int64)
 with rasterio.open(p+'/landcover_pa.tif') as ds:
  arrds=ds
  for r in range(0,ds.height,256):
   h=min(256,ds.height-r); chunkbox=box(*rasterio.transform.array_bounds(h,ds.width,ds.transform*rasterio.Affine.translation(0,r)))
   ids=tree.query(chunkbox)
   if not len(ids): continue
   shapes=((geoms[int(i)],int(i)+1) for i in ids)
   labels=rasterize(shapes,out_shape=(h,ds.width),transform=ds.transform*rasterio.Affine.translation(0,r),fill=0,dtype='int32')
   land=ds.read(1,window=Window(0,r,ds.width,h))
   dev=(land>=21)&(land<=24)&(labels>0)
   counts += np.bincount(labels[dev],minlength=len(polys)+1)[1:]
 return counts

ct=zonal(tracts); cc=zonal(counties)
print('pixels',ct.sum(),cc.sum(),'acre',ct.sum()*900/4046.8564224,cc.sum()*900/4046.8564224)
