import rasterio,os,numpy as np
from pyproj import Transformer
D=os.environ['AGENT_DATA_DIR'];W=os.environ['AGENT_WORKSPACE'];pt=(-76.277181,40.050097); tr=Transformer.from_crs(4326,26918,always_xy=True); x,y=tr.transform(*pt);print('projected',x,y)
p=os.path.join(W,'dem_accum.tif')
with rasterio.open(p) as r:
 print('raster',r.crs,r.bounds,r.res,r.nodata,r.dtypes,r.transform)
 row,col=r.index(x,y); print('pixel',row,col)
 a=r.read(1,window=((row-25,row+26),(col-25,col+26)))
 print('acc max near',a.max(),'source pixel',a[25,25], 'top samples',sorted(a.ravel(),reverse=True)[:15])
 # highest accumulation cells within 200m, coordinates
 inds=np.argwhere(a==a.max());
 for rr,cc in inds[:10]:
  xx,yy=r.xy(row-25+rr,col-25+cc); print('peak',xx,yy,'offset',np.hypot(xx-x,yy-y),'acc',a[rr,cc])
