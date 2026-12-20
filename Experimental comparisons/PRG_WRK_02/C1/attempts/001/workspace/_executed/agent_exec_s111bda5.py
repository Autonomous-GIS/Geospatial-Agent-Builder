import rasterio, os
from pathlib import Path
from rasterio.windows import from_bounds
import numpy as np
p=Path(os.environ['AGENT_DATA_DIR'])/'elevation_tx.tif'
with rasterio.open(p) as d:
 w=from_bounds(-98.2,29.8,-97.0,30.8,d.transform).round_offsets().round_lengths()
 a=d.read(1,window=w,masked=True)
 print('window',w,'valid',a.count(),'range',a.min(),a.max(),'pcts',np.percentile(a.compressed(),[1,50,99]))
 print('tags',d.tags(1))