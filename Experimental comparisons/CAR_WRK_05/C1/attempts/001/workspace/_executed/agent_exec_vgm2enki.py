import numpy as np, os,rasterio
from pathlib import Path
from rasterio.windows import from_bounds
from pyproj import Transformer
ext=(-2025495.9,2899357.0,-1837924.6,3063676.5); D=Path(os.environ['AGENT_DATA_DIR'])
lookup={11:0,12:0,21:1,22:1,23:1,24:1,31:2,52:2,71:2,41:3,42:3,43:3,81:4,82:4,90:5,95:5}
with rasterio.open(D/'landcover_wa.tif') as r:
 w=from_bounds(*ext,transform=r.transform).round_offsets().round_lengths().intersection(rasterio.windows.Window(0,0,r.width,r.height))
 h=min(2200,int(w.height)); ww=min(2600,int(w.width)); raw=r.read(1,window=w,out_shape=(h,ww),resampling=rasterio.enums.Resampling.nearest)
 t=Transformer.from_crs(4326,5070,always_xy=True);x,y=t.transform(-122.319722,47.597222)
 # positions within raster_extent and axis extents
 b=rasterio.windows.bounds(w,r.transform)
 for bounds in (b,ext):
  col=int((x-bounds[0])/(bounds[2]-bounds[0])*ww); row=int((bounds[3]-y)/(bounds[3]-bounds[1])*h)
  print('bounds',bounds,'raster pos',row,col,'raw',raw[row,col], 'neighbors',np.unique(raw[row-10:row+10,col-10:col+10],return_counts=True))
