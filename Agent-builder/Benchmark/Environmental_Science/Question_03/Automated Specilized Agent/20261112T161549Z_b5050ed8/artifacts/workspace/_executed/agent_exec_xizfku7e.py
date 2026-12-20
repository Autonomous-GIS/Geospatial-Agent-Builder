import os, rasterio, numpy as np, pandas as pd
from pathlib import Path
from pyproj import Transformer
D=Path(os.environ['AGENT_DATA_DIR'])
with rasterio.open(D/'epa_2024_idw_8_neighbors.tif') as ds:
 a=ds.read(1,masked=True)
 # locate top and bottom pixel centers
 for name,flatidx in [('min',np.ma.argmin(a)),('max',np.ma.argmax(a))]:
  r,c=np.unravel_index(flatidx,a.shape); x,y=ds.xy(r,c); lon,lat=Transformer.from_crs(ds.crs,'EPSG:4326',always_xy=True).transform(x,y)
  print(name,'value',float(a[r,c]),'rowcol',r,c,'xy',x,y,'lonlat',lon,lat)
 # raster split by longitude approx within transformed cells for rough geographic gradients
 rows,cols=np.where(~np.ma.getmaskarray(a)); vals=a.data[rows,cols]
 xs=ds.transform.c + (cols+.5)*ds.transform.a; ys=ds.transform.f + (rows+.5)*ds.transform.e
 tr=Transformer.from_crs(ds.crs,'EPSG:4326',always_xy=True); lons,lats=tr.transform(xs,ys)
 bins=pd.cut(lons,[-100,-78,-76,-74,-72,-60],labels=['west<-78','-78:-76','-76:-74','-74:-72','east>-72'])
 print(pd.DataFrame({'lon':lons,'lat':lats,'v':vals,'bin':bins}).groupby('bin',observed=True).v.agg(['count','mean','median','min','max']).round(2))