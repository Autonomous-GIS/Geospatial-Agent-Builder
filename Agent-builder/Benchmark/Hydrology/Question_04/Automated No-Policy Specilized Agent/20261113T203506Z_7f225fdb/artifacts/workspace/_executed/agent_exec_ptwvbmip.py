import rasterio,os,numpy as np
from pyproj import Transformer
r=rasterio.open(os.path.join(os.environ['AGENT_WORKSPACE'],'dem_accum.tif'));x,y=Transformer.from_crs(4326,26918,always_xy=True).transform(-76.277181,40.050097); row,col=r.index(x,y)
a=r.read(1,window=((row-30,row+31),(col-30,col+31)))
inds=np.argwhere(np.abs(a)>100000)
ls=[]
for rr,cc in inds:
 xx,yy=r.xy(row-30+rr,col-30+cc); dist=np.hypot(xx-x,yy-y)
 if dist<150: ls.append((dist,a[rr,cc],xx,yy,row-30+rr,col-30+cc))
print('within 150m high cells',len(ls)); print(sorted(ls)[:20])
