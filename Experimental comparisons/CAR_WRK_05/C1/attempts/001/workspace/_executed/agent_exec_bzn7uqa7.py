import os,rasterio
from pathlib import Path
from rasterio.windows import from_bounds
D=Path(os.environ['AGENT_DATA_DIR']); ext=(-2025495.9,2899357,-1837924.6,3063676.5)
with rasterio.open(D/'landcover_wa.tif') as r:
 w=from_bounds(*ext,transform=r.transform).round_offsets().round_lengths().intersection(rasterio.windows.Window(0,0,r.width,r.height)); print(w);print('bounds',rasterio.windows.bounds(w,r.transform)); print('transformed corner',r.transform * (w.col_off,w.row_off))
