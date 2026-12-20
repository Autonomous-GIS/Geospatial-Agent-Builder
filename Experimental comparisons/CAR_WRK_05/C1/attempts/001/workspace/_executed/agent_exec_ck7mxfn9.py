import os, rasterio, numpy as np
from pathlib import Path
from rasterio.windows import from_bounds
D=Path(os.environ['AGENT_DATA_DIR']); extent=(-2025495.9,2899357.0,-1837924.6,3063676.5)
with rasterio.open(D/'landcover_wa.tif') as r:
 w=from_bounds(*extent,transform=r.transform).round_offsets().round_lengths().intersection(rasterio.windows.Window(0,0,r.width,r.height)); a=r.read(1,window=w)
 vals,c=np.unique(a,return_counts=True); print(a.shape,dict(zip(vals.tolist(),c.tolist())))
 # at original around Seattle grid central window sample coordinate stats
 from pyproj import Transformer
 t=Transformer.from_crs(4326,5070,always_xy=True); x,y=t.transform(-122.33,47.60); rr,cc=r.index(x,y); z=r.read(1,window=rasterio.windows.Window(cc-100,rr-100,200,200)); print('city neighborhood',np.unique(z,return_counts=True))
