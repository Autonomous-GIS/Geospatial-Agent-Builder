from rasterio.features import rasterize
from affine import Affine
from shapely.geometry import box
from shapely.geometry import mapping
import numpy as np
m=rasterize([(mapping(box(1,1,3,3)),1)],out_shape=(4,4),transform=Affine(1,0,0,0,-1,4),fill=0,all_touched=True)
c=rasterize([(mapping(box(1,1,3,3)),1)],out_shape=(4,4),transform=Affine(1,0,0,0,-1,4),fill=0,all_touched=False)
print(c, c.sum(),m,m.sum())