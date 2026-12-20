import os,pathlib,numpy as np,rasterio,fiona,math
from rasterio.features import geometry_mask,rasterize
from rasterio.transform import from_origin
from rasterio.warp import reproject,Resampling
from rasterio.windows import Window
from rasterio.transform import Affine
from shapely.geometry import box,shape
from shapely.ops import transform as shp_transform
from pyproj import Transformer
from collections import Counter
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
with rasterio.open(root/'landcover_az.tif') as s:
 print('LC namespaces',s.tag_namespaces(),'all', {ns:s.tags(ns=ns) for ns in s.tag_namespaces()})
with rasterio.open(root/'elevation_az.tif') as s:
 print('EL namespaces',s.tag_namespaces(),'all',{ns:s.tags(ns=ns) for ns in s.tag_namespaces()})
# Correct whole-output histogram
with rasterio.open(ws/'joint_coverage.tif') as s:
 hist=Counter()
 for r in range(0,s.height,512):
  a=s.read(1,window=Window(0,r,s.width,min(512,s.height-r)))
  vals,cnts=np.unique(a,return_counts=True)
  hist.update(dict(zip(vals.tolist(),cnts.tolist())))
 print('joint_tif_histogram',dict(hist))
# Hand-check raster mask polarity and valid zero versus nodata behavior
from rasterio.features import geometry_mask
geom=[box(0,0,2,2).__geo_interface__]
aoi=~geometry_mask(geom,out_shape=(3,3),transform=from_origin(0,3,1,1),all_touched=False)
vals=np.array([[0,1,2],[3,255,5],[6,7,8]],dtype='uint8'); mask=np.ones((3,3),dtype='bool'); mask[1,1]=False
joint=aoi&mask
print('toy aoi',aoi.astype(int).tolist(),'toy_valid',mask.astype(int).tolist(),'toy_joint',joint.astype(int).tolist(),'counts',int(aoi.sum()),int(joint.sum()))
assert aoi.sum()==4 and joint.sum()==3 and not joint[1,1]
