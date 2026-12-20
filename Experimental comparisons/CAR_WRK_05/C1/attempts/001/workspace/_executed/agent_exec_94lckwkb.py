import os,json
from pathlib import Path
import geopandas as gpd, rasterio, numpy as np
from rasterio.windows import from_bounds
from shapely.geometry import box
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
gdf=gpd.read_file(D/'counties.geojson')
king=gdf[gdf.GEOID=='53033'].to_crs(5070)
print('bounds',king.total_bounds,'crs',gdf.crs)
with rasterio.open(D/'landcover_wa.tif') as r:
 win=from_bounds(*king.total_bounds,transform=r.transform).round_offsets().round_lengths()
 arr=r.read(1,window=win)
 vals,cnt=np.unique(arr,return_counts=True)
 print('subset dims',arr.shape,'values',dict(zip(vals.astype(int).tolist(),cnt.tolist())))
