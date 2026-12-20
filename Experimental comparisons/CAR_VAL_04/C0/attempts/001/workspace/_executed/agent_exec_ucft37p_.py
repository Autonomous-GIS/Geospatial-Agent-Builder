import rasterio, geopandas as gpd, os, numpy as np
from rasterio.windows import from_bounds
from rasterio.warp import transform_bounds
r=os.path.join(os.environ['AGENT_DATA_DIR'],'elevation_pa.tif'); c=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')); g=c[c.GEOID=='42027'].to_crs('EPSG:4269').geometry.iloc[0]
with rasterio.open(r) as ds:
 b=g.bounds; w=from_bounds(*b,transform=ds.transform).round_offsets().round_lengths(); a=ds.read(1,window=w,masked=True)
 print('geom bounds',b,'window',w,'shape',a.shape)
 print('sample percentile m?',np.nanpercentile(a.compressed(),[0,1,25,50,75,99,100]),'coverage grid valid',a.count(), 'total',a.size)
 print('units tags',ds.tags(1))