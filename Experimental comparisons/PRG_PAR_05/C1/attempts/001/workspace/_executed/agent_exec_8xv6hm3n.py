from rasterio.features import rasterize
from affine import Affine
from shapely.geometry import box,mapping
for b in [(0.2,1.2,2.2,3.2),(.5,.5,2.5,2.5),(.2,.2,2.2,2.2)]:
 c=rasterize([(mapping(box(*b)),1)],out_shape=(4,4),transform=Affine(1,0,0,0,-1,4),fill=0,all_touched=False)
 t=rasterize([(mapping(box(*b)),1)],out_shape=(4,4),transform=Affine(1,0,0,0,-1,4),fill=0,all_touched=True)
 print(b,c.sum(),t.sum(),c.tolist(),t.tolist())