import geopandas as gpd, os, rasterio,numpy as np
from rasterio.warp import transform_bounds
root=os.environ['AGENT_DATA_DIR']; counties=gpd.read_file(os.path.join(root,'counties.geojson')); print(counties.crs, counties.columns); king=counties[(counties.STATEFP=='53')&(counties.COUNTYFP=='033')]; print(king.to_string()); print(king.total_bounds)
with rasterio.open(os.path.join(root,'landcover_wa.tif')) as r:
 b=transform_bounds(counties.crs,r.crs,*king.total_bounds); print('bounds raster',b)
 from rasterio.windows import from_bounds
 w=from_bounds(*b,transform=r.transform).round_offsets().round_lengths(); a=r.read(1,window=w); vals,c=np.unique(a,return_counts=True); print(list(zip(vals.tolist(),c.tolist())))