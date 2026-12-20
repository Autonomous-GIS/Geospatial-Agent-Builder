import os, rasterio, geopandas as gpd, pandas as pd, numpy as np
from pathlib import Path
from rasterio.windows import Window
D=Path(os.environ['AGENT_DATA_DIR'])
with rasterio.open(D/'landcover_wa.tif') as r:
 for lat,lon in [(47.597222,-122.319722),(47.55975,-122.338265),(47.498535,-122.278385),(47.568236,-122.308628),(47.6062,-122.3321),(47.450,-122.3)]:
  rr,cc=r.index(*rasterio.warp.transform('EPSG:4326',r.crs,[lon],[lat]))
  print(lat,lon,rr,cc,r.read(1,window=Window(cc-2,rr-2,5,5)))
