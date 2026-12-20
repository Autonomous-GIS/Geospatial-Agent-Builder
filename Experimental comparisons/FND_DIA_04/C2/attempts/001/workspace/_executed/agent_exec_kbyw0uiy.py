import os, json, rasterio, numpy as np, geopandas as gpd
from pathlib import Path
from rasterio.mask import mask
from rasterio.features import geometry_mask
from rasterio.warp import transform_bounds
base=Path(os.environ['AGENT_DATA_DIR']); county=gpd.read_file(base/'counties.geojson'); geom=county[county.NAME=='Travis'].to_crs(5070).geometry.iloc[0]
with rasterio.open(base/'landcover_tx.tif') as ds:
 print('LC transformed bounds', transform_bounds(5070,ds.crs,*geom.bounds))
 from rasterio.windows import from_bounds
 win=from_bounds(*transform_bounds(5070,ds.crs,*geom.bounds),transform=ds.transform).round_offsets().round_lengths()
 print('window',win)
 a=ds.read(1,window=win,masked=True)
 vals,c=np.unique(a.compressed(),return_counts=True)
 print('lc hist',dict(zip(vals.tolist(),c.tolist())))
with rasterio.open(base/'elevation_tx.tif') as ds:
 b=transform_bounds(5070,ds.crs,*geom.bounds)
 from rasterio.windows import from_bounds
 win=from_bounds(*b,transform=ds.transform).round_offsets().round_lengths()
 print('DEM window',win)
 a=ds.read(1,window=win,masked=True)
 print('dem valid count',a.count(),'stats',np.percentile(a.compressed(),[0,1,25,50,75,99,100]))
print('geom area equal area km2',geom.area/1e6)
