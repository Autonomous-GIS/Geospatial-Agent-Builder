import os,rasterio,numpy as np,pyproj
from scipy.ndimage import maximum_filter
ws=os.environ['AGENT_WORKSPACE']; base=os.environ['AGENT_DATA_DIR']
with rasterio.open(ws+'/dem_accumulation.tif') as d:
 a=d.read(1); print('acc metadata',d.nodata,d.dtypes,d.bounds)
 vals=a[np.isfinite(a)&(a!=-9999)]; print('min/max',vals.min(),vals.max(),'quantiles',np.quantile(vals,[0,.5,.9,.99,.999,.9999,1]),'neg count',int((vals<0).sum()))
 pxy=pyproj.Transformer.from_crs(4326,26918,always_xy=True).transform(-76.277181,40.050097); row,col=d.index(*pxy)
 for rad in [5,10,20,50,100,200,500]:
  sub=a[max(0,row-rad):row+rad+1,max(0,col-rad):col+rad+1]
  pos=np.unravel_index(np.argmax(sub),sub.shape); v=sub[pos]
  rr=max(0,row-rad)+pos[0]; cc=max(0,col-rad)+pos[1]; xx,yy=d.xy(rr,cc); dist=((xx-pxy[0])**2+(yy-pxy[1])**2)**.5
  print('rad',rad,'max',v,'idx',rr,cc,'distance',dist,'xy',xx,yy,'area km2',v*100/1e6)
with rasterio.open(ws+'/dem_basin.tif') as d:
 x=d.read(1); print('bas values',np.unique(x,return_counts=True),'cell count 1',int((x==1).sum()),'area',int((x==1).sum())*100/1e6,'bounds')
