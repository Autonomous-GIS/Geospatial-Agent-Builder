import geopandas as gpd, rasterio, os, numpy as np
from rasterio.windows import from_bounds
from shapely.geometry import mapping
from pyproj import Transformer
base=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(os.path.join(base,'counties.geojson'))
print('county CRS',g.crs)
pima=g[g.NAME=='Pima'].to_crs('EPSG:4269'); print(pima.total_bounds, pima.geometry.iloc[0].geom_type,pima.geometry.iloc[0].area)
with rasterio.open(os.path.join(base,'elevation_az.tif')) as s:
 geom=pima.geometry.iloc[0]
 w=from_bounds(*geom.bounds,s.transform).round_offsets().round_lengths()
 a=s.read(1,window=w,masked=True)
 print('win',w,'shape',a.shape,'min/max/mean/percentiles',a.min(),a.max(),np.percentile(a.compressed(),[1,25,50,75,99]),'valid%',a.count()/a.size)
 print('sample tags',s.tags())