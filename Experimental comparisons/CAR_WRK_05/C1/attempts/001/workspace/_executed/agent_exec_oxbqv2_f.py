import os,rasterio,numpy as np
from pathlib import Path
from rasterio.windows import from_bounds
D=Path(os.environ['AGENT_DATA_DIR']); ext=(-2025495.9,2899357,-1837924.6,3063676.5)
with rasterio.open(D/'landcover_wa.tif') as r:
 w=from_bounds(*ext,transform=r.transform).round_offsets().round_lengths().intersection(rasterio.windows.Window(0,0,r.width,r.height))
 raw=r.read(1,window=w,out_shape=(2200,2600),resampling=rasterio.enums.Resampling.nearest)
 from pyproj import Transformer
 x,y=Transformer.from_crs(4326,5070,always_xy=True).transform(-122.319722,47.597222)
 col=round((x-ext[0])/(ext[2]-ext[0])*2600); row=round((ext[3]-y)/(ext[3]-ext[1])*2200)
 print('pos',row,col,'downsample vals around',np.unique(raw[row-20:row+20,col-20:col+20],return_counts=True))
 print('around fig/site expected',raw[row,col])
