import os, rasterio, numpy as np
from pathlib import Path
from rasterio.windows import Window
from pyproj import Transformer
D=Path(os.environ['AGENT_DATA_DIR']); t=Transformer.from_crs(4326,5070,always_xy=True)
with rasterio.open(D/'landcover_wa.tif') as r:
 for lat,lon in [(47.597222,-122.319722),(47.55975,-122.338265),(47.498535,-122.278385),(47.568236,-122.308628),(47.6062,-122.3321),(47.45,-122.3)]:
  x,y=t.transform(lon,lat); rr,cc=r.index(x,y)
  print(round(x),round(y), 'rc',rr,cc,'at',int(r.read(1,window=Window(cc,rr,1,1))[0,0]))
