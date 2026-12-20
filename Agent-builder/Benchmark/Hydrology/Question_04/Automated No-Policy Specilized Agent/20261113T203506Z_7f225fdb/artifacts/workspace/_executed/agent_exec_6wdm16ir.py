import rasterio, numpy as np, os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'dem_accum.tif')
with rasterio.open(p) as r:
 a=r.read(1); print('min/max/quantiles',np.nanmin(a),np.nanmax(a),np.quantile(a,[.5,.9,.99,.999,.9999]))
 from pyproj import Transformer
 x,y=Transformer.from_crs(4326,26918,always_xy=True).transform(-76.277181,40.050097)
 row,col=r.index(x,y)
 for radius in [5,20,50,100,250,500,1000]:
  nr=int(radius/10); w=a[max(0,row-nr):row+nr+1,max(0,col-nr):col+nr+1]; print(radius,w.max())
