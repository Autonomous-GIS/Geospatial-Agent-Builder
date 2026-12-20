import os, rasterio, geopandas as gpd, numpy as np
from pathlib import Path
from rasterio.windows import from_bounds,Window
from exactextract import exact_extract
p=Path(os.environ['AGENT_DATA_DIR']); c=gpd.read_file(p/'tracts_az.gpkg').query("STATEFP=='04' and COUNTYFP=='005'")
with rasterio.open(p/'landcover_az.tif') as s:
 c=c.to_crs(s.crs); b=c.total_bounds; win=from_bounds(*b,transform=s.transform).round_offsets().round_lengths(); print('window',win)
 with rasterio.open(p/'landcover_az.tif') as src:
  raw=src.read(1,window=win,masked=True); print(raw.shape,raw.count(),np.unique(raw.compressed(),return_counts=True))
# temporarily run outputs / debug exactextract's table with bands
