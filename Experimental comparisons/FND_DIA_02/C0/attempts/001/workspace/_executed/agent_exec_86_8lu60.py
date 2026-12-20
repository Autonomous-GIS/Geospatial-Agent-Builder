import rasterio, json, numpy as np
from pathlib import Path
from shapely.geometry import shape
f=next(x for x in json.load(open(Path(__import__('os').environ['AGENT_DATA_DIR'])/'counties.geojson'))['features'] if x['properties']['NAME']=='Travis')
g=shape(f['geometry']); print(g.geom_type,g.bounds)
with rasterio.open(Path(__import__('os').environ['AGENT_DATA_DIR'])/'elevation_tx.tif') as ds:
 print(ds.bounds, ds.crs)
 # approximate region within bounds in lon lat, stats window
 from rasterio.windows import from_bounds
 w=from_bounds(-98.2,30.0,-97.2,30.7,ds.transform).round_offsets().round_lengths()
 a=ds.read(1,window=w,masked=True); print(a.shape,a.min(),a.max(),np.ma.mean(a),np.ma.std(a))
