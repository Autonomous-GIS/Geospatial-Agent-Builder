import rasterio,os,numpy as np
from pyproj import Transformer
p=os.path.join(os.environ['AGENT_WORKSPACE'],'dem_accum_sfd.tif');x,y=Transformer.from_crs(4326,26918,always_xy=True).transform(-76.277181,40.050097)
with rasterio.open(p) as r:
 a=r.read(1); row,col=r.index(x,y); print('stats',a.min(),a.max(),np.quantile(a,[.99,.999,.9999]),'point',a[row,col]);
 for radius in [50,100,250,500,1000]:
  n=radius//10; w=a[row-n:row+n+1,col-n:col+n+1];ix=np.unravel_index(np.argmax(w),w.shape);xx,yy=r.xy(row-n+ix[0],col-n+ix[1]);print(radius,'max',w[ix],'offset',np.hypot(xx-x,yy-y),'coord',xx,yy)
